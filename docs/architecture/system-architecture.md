# Mimir — System Architecture Document (SAD)

| Attribute | Value |
|---|---|
| Intended repository location | `docs/architecture/system-architecture.md` |
| Date | 2026-12-31 |
| Audience | System-design, software-design, implementation, orchestration and independent architectural-review agents; human design owner |
| Status | Sections 1–2 finalized at product-scope and functional-requirement levels; Section 3 quality requirements, benchmark policy, architectural constraints and trade-off decisions approved; Section 4 system context, human actors, external systems, system boundary, external dependency responsibilities and environmental assumptions approved; Sections 5–13 composed for coherent baseline review; architecture approval pending |
| Design phase | Phase 1 — Agent-oriented system architecture |

> **Design status:** The owner has approved the SAD structure and conventions (D01-01–D01-08), the product and V1 architectural direction (D01-09–D01-24), and the non-destructive V1 user-data lifecycle (D01-25, 2026-12-21). Section 1 is finalized at the product-scope level as amended by D01-25. Section 2 is finalized; all nine functional domains are approved (owner reviews 2026-12-17–2026-12-22): SYS-FR-001–SYS-FR-155 are assigned, comprising 150 active V1 requirements and five deferred identifiers (SYS-FR-012, SYS-FR-028, SYS-FR-077–SYS-FR-079). These deferred requirements are not V1 implementation or acceptance obligations. Section 3.1 is approved (SYS-QA-001–SYS-QA-012, owner review 2026-12-22), including benchmark execution and verification policy; reference environment, measured baseline and final numerical acceptance thresholds remain pending. Section 3.2 is approved (SYS-QA-013–SYS-QA-025, owner review 2026-12-22); numerical resource budgets and measured reference profiles remain pending. Section 3.3 is approved (SYS-QA-026–SYS-QA-039, owner review 2026-12-22); measured supported scale, precise capacity limits and technology mechanisms remain pending. Section 3.4 is approved (SYS-QA-040–SYS-QA-054, owner review 2026-12-24); recovery measurements, precise deadlines and detailed operational/verification policies remain pending. Section 3.5 is approved (SYS-QA-055–SYS-QA-071, owner review 2026-12-24); physical schemas, transaction and provider guarantees, and detailed enforcement/verification mechanisms remain pending. Section 3.6 is approved (SYS-QA-072–SYS-QA-090, owner review 2026-12-24); detailed threat model, enforcement mechanisms, protection configuration, provider feasibility and security verification remain pending. Section 3.7 is approved (SYS-QA-091–SYS-QA-106, owner review 2026-12-24), including explicit Single Responsibility Principle enforcement; detailed decomposition, class design, fitness functions and review mechanisms remain pending. Section 3.8 is approved (SYS-QA-107–SYS-QA-121, owner review 2026-12-24); specific provider compatibility, migration and evolution mechanisms, extension contracts and verification remain pending. Section 3.9 is approved (SYS-QA-122–SYS-QA-140, owner review 2026-12-24), including targeted risk-based verification, traceable evidence reuse and engineering efficiency characterization; detailed selection, invocation, evidence and CI mechanisms remain pending. Section 3.10 is approved (SYS-QA-141–SYS-QA-157, owner review 2026-12-24); detailed instrumentation, diagnostic schemas, resource/retention policies, technologies and verification remain pending. Section 3.11 is approved (SYS-QA-158–SYS-QA-174, owner review 2026-12-25); supported environment matrix, hardware/runtime compatibility evidence, deployment technologies, configuration, installation, transfer, upgrade and verification details remain pending. Section 3.12 is approved (SYS-CON-001–SYS-CON-023, owner review 2026-12-27); detailed realization, enforcement, technology choices and evidence remain pending. Section 3.13 is approved (D01-26–D01-38, owner review 2026-12-27); Section 3 is complete at the approved requirements and architectural-driver policy level, with detailed characterization, feasibility, realization and acceptance evidence pending. Section 4.1 is approved (D01-39–D01-44, owner review 2026-12-27), including system context and software/deployment boundary viewpoints; detailed actor, dependency, ownership and environmental design remains pending. Section 4.2 is approved (D01-45–D01-51, owner review 2026-12-27), including human actor, authority and identity boundaries; detailed authentication, permissions and administration mechanisms remain pending. Section 4.3 is approved (D01-52–D01-59, owner review 2026-12-27), including logical external-system inventory, conditional dependencies and capability-criticality policy; detailed ownership, responsibilities, technology, placement and compatibility evidence remain pending. Section 4.4 is approved (D01-60–D01-67, owner review 2026-12-27), including formal responsibility classification, canonical application ownership, delegated memory and inference behavior, independent clients, environmental responsibilities, cross-boundary accountability and exclusions; detailed dependency assurances, environmental assumptions and realization remain pending. Section 4.5 is approved (D01-68–D01-78, owner review 2026-12-27), including dependency guarantees, cross-boundary failure and recovery, compatibility and evidence-based conformance; dependency-specific feasibility, realization, environmental assumptions and acceptance evidence remain pending. Section 4.6 is approved (D01-79–D01-89, owner review 2026-12-27), including platform and resource assumptions, workload profiles, verified acceleration, conditional connectivity, host trust, storage/recovery, time and lifecycle assumptions, provisioning and readiness. Section 4 is complete at the system-context and boundary level (D01-39–D01-89); detailed compatibility, security, technology, deployment and realization evidence remains pending. Sections 5–13 are now consolidated into linked architecture modules for coherent owner baseline review; December 30 confirmed decisions and the December 31 D00-14 governance amendment are recorded. Overall architecture approval, provider/platform feasibility and implementation authorization remain pending. Only explicitly approved requirements and decisions are authoritative; explanatory scenarios, headings and unfinished entries do not expand scope. No implementation work is authorized by this document's current revision.

## Contents

- **Part I — System foundations**
  - [0. Document Governance](#0-document-governance)
  - [1. Purpose, Vision and Scope](#1-purpose-vision-and-scope)
  - [2. Functional Requirements](#2-functional-requirements)
  - [3. Quality Attributes and Constraints](#3-quality-attributes-and-constraints)
- **Part II — System architecture**
  - [4. System Context and Boundaries](#4-system-context-and-boundaries)
  - [5. System Decomposition and Architectural Strategy](#5-system-decomposition-and-architectural-strategy)
  - [6. Integration and Communication Architecture](#6-integration-and-communication-architecture)
  - [7. Data and Information Architecture](#7-data-and-information-architecture)
  - [8. Security and Trust Architecture](#8-security-and-trust-architecture)
- **Part III — Infrastructure and operations**
  - [9. Technology Architecture](#9-technology-architecture)
  - [10. Deployment Architecture](#10-deployment-architecture)
  - [11. Operational Resilience and Lifecycle](#11-operational-resilience-and-lifecycle)
- **Part IV — Evolution and architectural governance**
  - [12. Extensibility and Architectural Evolution](#12-extensibility-and-architectural-evolution)
  - [13. Architectural Conformance and Verification](#13-architectural-conformance-and-verification)

## 0. Document Governance

**Status:** Approved structural and governance direction; does not constitute approval of substantive system architecture.

### 0.1 Purpose of the document

The SAD defines Mimir's target system architecture and system-level requirements. It specifies what the system must accomplish, the boundaries and responsibilities of its constituent systems, and the constraints and decisions governing their interactions.

The SAD has six objectives:

1. Specify functional and non-functional requirements.
2. Establish system decomposition, external dependencies and responsibility allocation.
3. Establish architectural constraints for downstream software designs.
4. Document technology decisions and their architectural rationale.
5. Define integration, data ownership and trust boundaries at system level.
6. Enable independent architectural conformance assessment and system verification.

The existing Mimir implementation is not the target architecture baseline. Historical owner-approved decisions are inputs to be reconciled under the Phase 0 governance rules. Preserve established requirements unless they are explicitly revised; do not adopt existing code, task briefs or implementation workarounds as design authority.

### 0.2 Intended audience

The primary consumers are agents responsible for architecture, downstream software design, implementation and independent architectural review. The SAD also enables the human owner to evaluate and approve architectural decisions.

The SAD MUST communicate system-level obligations explicitly enough for agents to identify what is required, prohibited, delegated or unresolved. It MUST NOT prescribe internal implementation decisions that are neither system-level concerns nor necessary to preserve an approved architectural constraint.

One system architecture governs the backend and the future CLI/TUI and web software designs. The backend is the current design and delivery scope; future client designs are deferred. Under D00-14, references to an SDD in previously approved source requirements mean the necessary downstream design and contract artifacts, not a comprehensive upfront SDD prerequisite. Describing context and shared interface boundaries for clients does not authorize their implementation.

### 0.3 Specification authority

The shared conventions in [Backend architecture and outcome-design governance](../design/backend/00-document-governance.md) apply to this document. That section governs normative interpretation, authority, changes, conflict handling, design autonomy, verification and the broader design-development roadmap.

Authority is allocated by subject matter, not by a simplistic rule that one artifact overrides all others.

| Concern | SAD authority | Downstream outcome design / contract authority |
|---|---|---|
| Product scope and system requirements | Defines the supported product capabilities, exclusions and system-wide obligations. | Specifies how the allocated capabilities and obligations are realized. |
| Architectural boundaries | Defines high-level subsystems, external systems, system responsibilities and dependency constraints. | Defines software architecture, internal components and permitted dependencies. |
| Technology selection | Establishes approved technology roles, constraints and replacement boundaries. | Establishes concrete integration and usage patterns within those constraints. |
| Information ownership | Defines system-level sources of truth, authority and data lifecycle requirements. | Defines software-level ownership, schemas, repositories, transactions and detailed data behavior. |
| Interfaces | Establishes required system interfaces, communication strategy, ownership and compatibility constraints. | Specifies operation semantics; approved machine-readable contracts own exact schemas and wire formats. |
| Security | Defines system-level security objectives, trust boundaries, isolation and protection obligations. | Specifies enforcement mechanisms and detailed security behavior. |
| Deployment and operations | Defines deployment topology, system lifecycle and recovery outcomes. | Specifies physical configuration, operational procedures and realization mechanisms. |
| Verification | Defines system conformance obligations and acceptance outcomes. | Defines software-level verification and fitness tests; verification artifacts supply evidence. |

ADRs authorize and explain significant decisions and changes. They are not a competing specification of the approved architecture. A decision that changes the SAD MUST be reflected in the canonical section and affected downstream designs or contracts.

Implementation tasks and source code do not have independent architectural authority. A conflict between approved artifacts requires escalation and explicit resolution according to Phase 0 governance, not arbitrary selection or silent modification.

### 0.4 Normative conventions

The SAD uses the approved common vocabulary: MUST, MUST NOT, SHOULD, SHOULD NOT and MAY. See [Phase 0 normative conventions](../design/backend/00-document-governance.md#07-normative-conventions).

Distinguish normative requirements, invariants, rationale, implementation discretion, illustrative examples and open decisions. A diagram MUST NOT be the sole expression of an architecturally significant constraint. Use Markdown cross-references and textual diagrams (for example, Mermaid where adequate), with corresponding normative text.

#### 0.4.1 System requirement identifiers

Use stable, unique identifiers for independently verifiable requirements and significant invariants, consistent with Phase 0.

| Pattern | Meaning |
|---|---|
| `SYS-FR-NNN` | Functional requirement |
| `SYS-QA-NNN` | Quality attribute requirement |
| `SYS-CON-NNN` | Mandatory system constraint |
| `SYS-ARCH-NNN` | Architectural structural requirement |
| `SYS-INV-NNN` | System-level invariant |

These are identifier patterns, not assigned requirements. The numeric suffix distinguishes requirements within a category. A requirement is defined in its canonical section; ordinary explanatory cross-references use Markdown links. Do not independently define the same requirement in multiple documents. Preserve assigned requirement identities in accordance with Phase 0.

#### 0.4.2 Significant system requirement template

Use the following fields for significant system requirements. Routine normative prose need not repeat the entire template where the relevant information is already unambiguously established.

| Field | Content |
|---|---|
| Requirement ID | Stable identifier from the appropriate category. |
| Requirement | Explicit normative obligation, prohibition or permitted behavior. |
| Applicability | Systems, environments, preconditions or circumstances within which the statement applies. |
| Rationale | Architectural driver or design reason for the requirement. |
| Allocation | Subsystems or downstream design responsibilities that must realize it. |
| Verification | Observable result or evidence by which satisfaction will be demonstrated. |

When allocation or verification depends on a later design section, track the unresolved matter explicitly; do not infer an owner or claim that verification is complete.

**Authoring template (not a requirement):**

```markdown
#### SYS-<CATEGORY>-<NNN> — <Requirement title>

- **Requirement:** <Normative statement>
- **Applicability:** <Scope and conditions>
- **Rationale:** <Reason>
- **Allocation:** <Responsible subsystem or downstream design reference>
- **Verification:** <Observable result, method and required evidence>
```

#### 0.4.3 Quality attribute scenarios

Define quality attributes using measurable or otherwise objectively verifiable scenarios where appropriate.

| Field | Content |
|---|---|
| Stimulus | Event or condition that exercises the quality attribute. |
| Environment | Workload, operational state or other relevant conditions. |
| Affected resource | System or information resource to which the scenario applies. |
| Required response | Observable system behavior and applicable limits or thresholds. |
| Verification | Method and evidence for assessing whether the response satisfies the requirement. |

Scenarios elaborate canonical requirements. Do not invent performance targets, retention periods, resource limits or failure semantics before design approval. Where an exact threshold cannot yet be justified, identify the open decision or feasibility evidence needed to establish it.

#### 0.4.4 Technology decision conventions

For architecturally significant technology selections, document:

| Field | Content |
|---|---|
| Selected technology | Approved technology and relevant version constraints. |
| Architectural role | Responsibilities allocated to the technology. |
| Selection rationale | Relationship to functional requirements, quality attributes and constraints. |
| Constraints | Required compatibility, configuration or usage conditions. |
| Alternatives | Significant alternatives and the rationale for their disposition, where relevant. |
| Replacement boundary | Permitted coupling and necessary extension or substitution boundaries. |
| Feasibility evidence | Validation needed for uncertain capabilities or compatibility. |

Record the associated approved decision and identify unresolved feasibility questions. A technology mentioned in a heading or historical source is not an approved selection.

#### 0.4.5 Traceability

System requirements may be allocated to multiple downstream SDDs. A software requirement may realize multiple system requirements. Support many-to-many references without duplicating normative text.

The canonical design documents establish the requirements. Derived mappings, verification specifications, implementation tasks and evidence registries reference them. Do not create independent requirement obligations in derived artifacts. The final system allocation and verification mapping will be established in Section 13.

### 0.5 Document relationships

The SAD is one logical architecture: Sections 0–4 retain exact system requirement and decision text in this file; Sections 5–13 link to [composed domain and shared architecture modules](composition/README.md) and selective source locators. The historical organizational diagram below describes scope, not a required comprehensive downstream SDD.

```text
docs/
├── architecture/
│   └── system-architecture.md
├── design/
│   ├── backend/
│   │   └── 00-document-governance.md
│   ├── cli/                      # Future
│   └── web/                      # Future
├── decisions/
└── verification/
```

The composition index is the concise entry point for selectively loading architecture by responsibility, with traceability to complete approved source requirements. The diagram is historical; future clients and their design remain deferred.

The SAD is divided into four parts: system foundations (Sections 0–3), system architecture (Sections 4–8), infrastructure and operations (Sections 9–11), and evolution and architectural governance (Sections 12–13).

### 0.6 Design status and change control

#### 0.6.1 Approved Phase 1 structure decisions

The historical decisions below were owner-approved with no additional considerations. D00-14 and the December 30 composable-architecture direction amend the physical-document and downstream-SDD interpretations in D01-01–03, D01-06 and D01-08; one logical system architecture, source authority, stable identifiers and coherent architecture approval remain binding. Preserve original wording for traceability.

| Decision | Approved direction |
|---|---|
| D01-01 | One system architecture governs the backend and subsequent CLI/TUI and web SDDs. |
| D01-02 | Initially maintain a single Markdown SAD with fourteen sections organized into four parts. |
| D01-03 | Establish the approved ownership boundaries between SAD and downstream SDDs. |
| D01-04 | Use objectively verifiable quality attribute scenarios where appropriate. |
| D01-05 | Document technology roles, selection rationale, constraints, replacement boundaries and feasibility. |
| D01-06 | Adopt system-level requirement identifiers and traceability into downstream SDDs. |
| D01-07 | Use the six-field requirement specification template for significant system requirements. |
| D01-08 | Develop requirements and architectural drivers before finalizing technology and deployment decisions; obtain architecture baseline approval before Phase 2. |

#### 0.6.2 Design development sequence

| Order | Focus | Sections |
|---|---|---|
| 1 | Product vision, scope and functional requirements | 1–2 |
| 2 | Architectural drivers and quality attributes | 3 |
| 3 | System context, boundaries and decomposition | 4–5 |
| 4 | Integration, information architecture and trust | 6–8 |
| 5 | Technology, deployment and operational resilience | 9–11 |
| 6 | Extensibility and evolution | 12 |
| 7 | Architectural conformance, completeness, feasibility and traceability | 13 |
| 8 | Comprehensive Phase 1 review and owner approval of the system architecture baseline | All sections |

Iteration between sections is permitted when discoveries require architectural refinement. Reconcile upstream and downstream decisions using approved change control. Changes to approved design MUST follow Phase 0 governance.

The status of an individual section or decision MUST be distinguishable from approval of the entire SAD. Completion of Phase 1 requires owner approval of the coherent system architecture before progression to Phase 2. Phase 1 completion does not itself authorize implementation or assessment. D00-14 replaces the intervening comprehensive software-design approval gate with authorized architecture-to-implementation assessment and outcome planning, followed by incremental agent-driven design.

**Current next action:** Review the composed Sections 5–13 and the decision/evidence register for coherent Phase 1 baseline approval. Maintain the approved requirements and constraints, resolve actual conflicts, and distinguish pending provider/platform feasibility and measured release thresholds from already-approved policies. Refer to the [composition index](composition/README.md) and [D00-14 amendment](composition/governance-amendment.md). After architecture baseline approval and separate authorization, proceed to architecture-to-implementation assessment. No implementation, contract or provider change is authorized by this candidate.

## 1. Purpose, Vision and Scope

**Status:** Finalized product-scope baseline (2026-12-17), amended by D01-25 (2026-12-21). Product vision, objectives, V1 capability and exclusion boundaries, provider composability and minimal infrastructure direction are approved through D01-09–D01-25. The problem statement, actors, usage scenarios, assumptions and terminology consolidate those decisions; they do not introduce new functionality. Detailed system requirements, architecture and implementation mechanisms remain pending in subsequent sections.

This section establishes product intent, intended users, boundaries and release scope independently of detailed implementation. Section 2 derives functional requirements from this baseline; subsequent architecture sections determine how to satisfy them. References to historical technology choices are governed by the approvals and pending feasibility decisions stated below.

### 1.1 Product vision

**D01-09 — Product vision and V1 direction (owner-approved, 2026-12-17).**

Mimir is an extensible personal AI assistant distinguished by its durable memory system, rather than a simple conversational chatbot. Memory is the foremost product capability and a foundational architectural driver.

V1 establishes the extensible personal assistant with memory backed by Mem0. The vision prioritizes memory-enabled assistance; it does not require implementing a general-purpose agent platform in V1.

Long-term product direction includes an agent harness supporting agentic skill extensions. This capability is deferred beyond V1. The architecture may accommodate future evolution through justified extension boundaries, but the vision does not authorize implementing the harness, a skill runtime or speculative extension infrastructure in V1.

The specific memory-provider integration, deployment model, memory behavior, verification obligations, and extension boundaries will be established in the subsequent architecture and software design sections.

### 1.2 Problem statement

Mimir addresses the need for personal AI assistance that develops durable, usable knowledge of an individual over time without making the individual's conversation archive, managed memory or choice of model dependent on a particular inference service.

Personal AI interactions often require users to re-establish relevant background, preferences and prior decisions. Durable conversation history alone does not provide the same capability as identifying and retrieving relevant, consolidated personal knowledge. The product therefore distinguishes authoritative conversation history from automatically managed memory and from the transient context assembled for any particular response.

The intended product must balance the following concerns, as established by the approved vision and objectives:

| Problem or user need | Approved product direction |
|---|---|
| Repeatedly explaining background, preferences and ongoing work | Memory-centric intelligence and contextual continuity (D01-09, D01-15, D01-17). |
| Relevant knowledge distributed across conversations | User-scoped memory retrieval and context assembly across conversation boundaries, within the approved context policy (D01-16–D01-17). |
| Limited visibility into automatically acquired information | Basic user visibility through read-only browsing of owned managed-memory records (D01-21, as amended by D01-25). |
| Dependence on a particular model host, account or billing arrangement | First-class local and remote inference, user-owned remote connections and explicit selection of separately billed alternatives (D01-10, D01-12–D01-14). |
| Hardware constraints for local model execution | A practical self-hosted assistant with authorized remote inference today while preserving fully local operation on suitable hardware (D01-10, D01-14). |
| Preserving ownership and privacy for multiple personal users | Private accounts, isolated information and provider authorizations; no shared user credentials or public service required in V1 (D01-11, D01-13, D01-22). |
| Loss of work, ambiguous failures or duplicate billable requests | Dependable execution, durable history, cancellation and recovery capabilities, and idempotent acceptance (D01-15–D01-16, D01-18). |
| Changing AI frameworks, hardware or future capabilities | Independently replaceable model and memory providers, one canonical backend, and justified extension boundaries without speculative V1 infrastructure (D01-19, D01-23–D01-24). |

The resulting product is a memory-centric personal assistant, not merely a chat interface, a general-purpose agent runtime, a hosted inference reseller, or a distributed AI platform. The problem statement explains the approved scope; it does not define additional acceptance obligations.

### 1.3 Product objectives

**D01-15 — Product objectives (owner-approved, 2026-12-17).**

| Objective | Approved direction |
|---|---|
| Memory-centric intelligence | Durable memory is the defining product capability. |
| Contextual continuity | Preserve relevant knowledge across conversations, sessions and inference providers. |
| Data sovereignty | Users retain ownership and control of their persistent information. |
| Inference independence | Support local and remote models as first-class capabilities. |
| Multi-user isolation | Maintain independent personal information, credentials and memories for each user. |
| Extensibility | Accommodate new providers, clients and future agentic capabilities without fundamental architectural redesign. |
| Dependable assistance | Provide reliable execution, durable history and predictable recovery behavior. |

These objectives are architectural drivers. Specific independently verifiable requirements, capability boundaries, trade-offs and acceptance criteria are derived and approved in subsequent sections; an objective alone does not authorize implementation of additional features.

### 1.4 Intended users and usage scenarios

**D01-11 — Foundational multi-user support (owner-approved, 2026-12-17).**

V1 MUST support multiple distinct user accounts on one Mimir deployment, even when initially operated by a single user. Each user's conversation history, projects, managed memories and other user-owned resources MUST be isolated from unauthorized access and modification by other users. Inference-provider identities, credentials, usage and authorization boundaries MUST preserve user isolation; one user's provider entitlement MUST NOT be implicitly shared with another user.

Multi-user support is a foundational product and security requirement, not a future retrofit. This approval does not authorize public network exposure, cloud hosting, shared user resources, enterprise identity features or specific database authorization mechanisms. Detailed identity, administration, tenancy, data ownership and enforcement design will be established in the relevant SAD and SDD sections.

#### 1.4.1 Intended users and actors

| Actor | Intended relationship to Mimir |
|---|---|
| Personal user | Authenticated individual using their own projects, conversations, memories and approved inference options. |
| Local-only user | Personal user who chooses local inference and does not need remote-provider credentials; uses the same core Mimir features on suitable hardware. |
| Remote-inference user | Personal user who explicitly authorizes their own remote provider connection and is responsible for their own external usage and charges. The same person may also use local inference. |
| Deployment administrator | Operator responsible for installation, configuration, locally hosted inference infrastructure, account provisioning and authorized maintenance. Administrative responsibilities do not imply ordinary access to users' private conversations, memories or remote entitlements. The administrator may also be a personal user. |
| Future hosted-family user | Possible later deployment context for the same individually owned user model. LAN, public and cloud-hosted access are deferred; this is not a V1 access path. |

These are conceptual actors and usage profiles, not a specification of additional account types, application roles, permission tables, billing mechanisms or network endpoints. A single user may adopt different inference profiles over time. Detailed access-control and administration design belongs in Sections 2, 8, 10 and 11 and the backend SDD.

#### 1.4.2 Representative V1 usage scenarios

The scenarios below illustrate the approved capability baseline. They are not independent functional requirements or test specifications. They do not prescribe model choices, timing guarantees, API endpoints or implementation sequences.

| Scenario | Intended user outcome | Governing decisions |
|---|---|---|
| Sustained personal assistance | Return to Mimir across sessions and conversations; retrieve relevant personal knowledge without having to resupply all background. Eligible completed conversations contribute to managed memory asynchronously. | D01-09, D01-15–D01-17 |
| Fully local operation | Run the self-hosted assistant on suitable hardware using local model operations; use conversation, context and managed-memory capabilities without a remote provider connection. | D01-10, D01-13–D01-14 |
| Remote inference from a self-hosted deployment | Explicitly authorize a personal remote model connection for routine use; keep authoritative information managed by the local deployment while allowing the selected provider to process authorized model input. | D01-10, D01-12–D01-14 |
| Explicit inference-provider change | When a personal usage allowance is exhausted or another model is preferred, the user selects an authorized alternative, including an individually billed provider. Retain their existing conversation and relevant memory without automatic billable fallback. | D01-12–D01-14, D01-20 |
| Project-oriented work and branching | Organize conversations into projects, continue prior conversations, branch or regenerate while preserving inherited history, and use project instructions and relevance signals within the approved context policy. | D01-16 |
| Standalone assistance | Ask a question without creating persistent conversation history or contributing to memory ingestion. Retrieve authorized context according to policy and recover temporary operational results within the established retention boundary. | D01-18 |
| Personal memory control | Inspect owned managed-memory records without exposing a permanent deletion or selective forgetting operation in V1. | D01-21, D01-25 |
| Multiple private users | Distinct local accounts use the same deployment while maintaining separate conversations, memories and remote authorizations; no shared subscription or central remote billing is required. | D01-11, D01-13, D01-22 |
| Interrupted generation | Recover an accepted operation or reconnect to its existing execution state, inspect its authoritative outcome and cancel explicitly where applicable, without silently issuing another generation request. | D01-16, D01-18 |
| Deployment administration and data lifecycle | Provision accounts, configure local infrastructure, maintain the deployment, perform coordinated on-demand backup and restoration, and perform controlled operational maintenance while preserving durable user data and isolation. | D01-16, D01-20, D01-24–D01-25 |

Proposed future scenarios involving household access from separate devices or cloud hosting, agentic skill use, and alternative managed-memory frameworks are outside the V1 operational scope. They define architectural evolution considerations only (D01-09, D01-10, D01-22–D01-24).

### 1.5 System scope

**D01-10 — Local-first architecture and inference deployment direction (owner-approved, 2026-12-17).**

Mimir is local-first, not restricted to local-only inference. V1 is a self-hosted application capable of using both locally hosted models and explicitly configured remote inference. The owner intends to use remote inference for practical daily assistance on current hardware, while retaining local inference for testing and eventual fully local self-hosting.

The deployment of Mimir and its authoritative information stores is distinct from the placement of model inference. Local-first means the user controls the self-hosted Mimir deployment and its persistent conversation and memory information; it does not imply that data sent to a remote model remains local. Remote inference requires an explicitly configured provider and disclosure of its applicable data-handling boundary.

V1 MUST support a fully local operating mode with suitable hardware, including the model operations necessary for its approved memory capabilities. V1 MUST support remote conversational inference using at least one approved external provider. Exact local and remote provider selections, their capabilities, operational constraints, configuration, and credential handling will be established in subsequent architecture sections.

The owner prefers OpenAI subscription-backed usage for routine personal remote inference, if a supported integration is feasible. OpenAI and Anthropic are candidates for remote inference, not a commitment to implement both in V1. The preferred subscription-backed route requires feasibility verification. The subsequent D01-12 decision establishes support for separately billed remote inference.

Longer-term product direction includes potential cloud hosting to serve family members. Cloud deployment and its additional security, tenancy, exposure, operational and provider-authorization requirements are deferred beyond V1; no cloud deployment is authorized by this direction.

**Research note (non-normative; feasibility to be reviewed in Section 9):** OpenAI documents a [Sign in with ChatGPT integration](https://developers.openai.com/siwc/quickstart) for eligible plan-backed inference in open-source and locally hosted apps, including a [developer example](https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt) and [preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations). Standard API billing is [separate from ChatGPT subscriptions](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform). Confirm eligibility, supported models and operations, streaming, cancellation, usage limits, token lifecycle, and applicability to Mem0's background extraction/consolidation calls before selecting this integration. Do not assume this mechanism covers embeddings, all model operations, cloud hosting, or cost-free unlimited use.

**D01-12 — Subscription-backed and pay-per-token remote inference (owner-approved, 2026-12-17).**

V1 MUST support a configured, separately billed remote inference path as an alternative to subscription-backed remote inference. The owner intends to primarily use an eligible OpenAI subscription when feasible, with the ability to select a compatible pay-per-token provider when the subscription allowance is exhausted or an alternative model is desired.

Provider-neutral inference boundaries MUST permit additional remote LLM providers to be integrated without redesigning the conversation archive, memory subsystem or core application behavior. This establishes an extensibility requirement and a paid remote inference capability; it is not a requirement to ship adapters for every remote provider in V1.

A user MUST be able to continue using their own conversation and memory context when switching between supported inference providers, subject to applicable model capabilities and configured authorization. Support for billable inference does not by itself authorize automatic charges, use of another user's credentials, or undisclosed transfer of context to a different provider. Exact provider selections, credentials, capability negotiation, model-selection behavior, explicit fallback initiation and cost controls remain decisions for subsequent architecture and software design. Automatic billable provider switching is excluded in V1 (D01-20).

**D01-13 — User-owned remote inference credentials (owner-approved, 2026-12-17).**

Each user who chooses remote inference MUST independently configure or authorize their own remote provider connection. Subscription usage, per-token charges, provider quotas and remote credential ownership belong to that user. Mimir MUST NOT implicitly use a different user's subscription, API key, provider entitlement or billing account.

V1 MUST NOT require a configured remote inference connection for a user who exclusively uses local inference. Deployments may manage locally hosted inference resources independently of remote user authorizations.

The intended product is not a paid service through which the deployment operator resells, subsidizes or allocates remote inference usage to other users. Shared administrator-funded remote provider credentials, subscription sharing, usage resale, central billing and chargeback are outside V1 scope. Credential storage, authorization, valid connection selection, revocation and isolation mechanisms will be specified in subsequent architecture and design sections.

**D01-14 — First-class local and remote inference (owner-approved, 2026-12-17).**

Local model inference and remote model inference are both first-class supported capabilities of V1. Local inference is not merely a development/test substitute, a fallback when remote inference is unavailable, or a deferred feature. The owner's present preference for remote inference reflects hardware constraints, not a product-level preference for remote execution.

V1 MUST provide an operational local inference path and an operational remote inference path, with provider-specific capabilities accounted for through the approved inference boundary. Both MUST integrate with the same canonical conversation and memory capabilities; the choice of inference location MUST NOT require a separate conversation archive or managed-memory system. Full local operation on suitable hardware remains a mandatory capability under D01-10, without requiring remote provider credentials or remote model calls for approved core functionality during such operation.

Exact provider/model selection, model configuration and hardware requirements, capability differences, workload placement, and verification criteria are assigned to the relevant architecture and software design sections. First-class support does not imply identical performance or unsupported model-specific features across providers.

**D01-23 — Composable and replaceable AI provider frameworks (owner-approved, 2026-12-17).**

Mimir MUST preserve independent, provider-neutral boundaries for model inference and managed memory. Ollama, the original local inference runtime, and Mem0, the selected V1 memory provider, MUST be replaceable by alternative frameworks or future Mimir-owned implementations without fundamental redesign of the application, conversation archive, context management, or public client contracts.

The model inference boundary owns the normalized interaction with local and remote model providers; the managed-memory boundary encapsulates provider-specific extraction, consolidation, indexing, retrieval, storage and lifecycle mechanisms. Neither boundary is required to share a generic provider interface. External provider SDK objects, storage representations and vendor-specific behaviors MUST remain encapsulated rather than become mandatory application or transport contracts.

The V1 memory provider remains Mem0 (D01-09 and D01-17); Ollama remains the original initial local-runtime candidate to reaffirm in Section 9. A replaceable provider is not a requirement for V1 to ship several memory frameworks, a plugin marketplace, a custom memory engine, automatic/hot replacement, or a universal zero-loss data migration mechanism. Provider-compatibility evidence, controlled data portability and migration/validation strategies must be addressed in later technology and software design sections rather than assumed.

**D01-24 — Minimal V1 infrastructure and technology evolution (owner-approved, 2026-12-17).**

The V1 deployment MUST remain simple, self-contained and self-hostable, using only the infrastructure needed to satisfy approved capabilities and quality requirements on a single host. Kubernetes and distributed/multi-host deployment are outside V1. The earlier single-host containerized deployment is a candidate to review in Sections 9–10, not a new approval of a particular packaging or orchestration technology.

Section 9 MUST explicitly distinguish the required V1 technology deliverables from potential later-version extensions for each significant technology selection. Future candidates (including cloud hosting or orchestration platforms if subsequently justified) are informational unless separately approved. The design MUST NOT impose implementation or operational complexity in V1 solely to support deferred deployment models.

Sections 10 and 12 will elaborate the approved deployment and evolution boundaries, including circumstances that could justify additional infrastructure. They MUST NOT authorize deferred capabilities without owner approval.

### 1.6 V1 capabilities

**Approved core direction (D01-09):** An extensible personal AI assistant with Mem0-backed memory.

**Approved deployment and inference direction (D01-10):** A self-hosted V1 with both fully local operation and remote conversational inference through an approved provider; see Section 1.5 for scope and feasibility constraints.

**Approved multi-user direction (D01-11):** Distinct user accounts with isolated owner-scoped data and authorization boundaries; see Section 1.4.

**Approved remote inference fallback (D01-12):** Subscription-backed inference preferred for personal use if feasible, with support for separately billed, configurable remote inference; see Section 1.5.

**Approved provider ownership (D01-13):** Remote inference credentials, subscriptions and charges are user-owned; local-only users do not require remote credentials.

**Approved inference parity (D01-14):** Local and remote inference are both first-class V1 capabilities, including a fully local operating mode; see Section 1.5.

**D01-16 — Core functional capabilities (owner-approved, 2026-12-17; amended by D01-25, 2026-12-21).**

The following capability baseline is approved for V1. Section 2 will formalize independently verifiable normative requirements and Section 3 will establish quality attributes. The table is product scope, not a declaration of specific package boundaries or implementation tasks.

| Functional domain | Approved V1 capabilities |
|---|---|
| Identity and access | Multiple private user accounts; administrator-provisioned accounts; authentication; persistent, revocable sessions; logout, disablement and reactivation; isolated access to user-owned resources. |
| Project management | Create, retrieve and modify projects; delete only empty projects; optional conversation association and reassignment; project-specific instructions; project affinity as a soft memory relevance signal, not mandatory partitioning. |
| Conversation management | Persist and retrieve conversation metadata, history, user and assistant messages; archive and restore conversations; preserve immutable history through message revisions; branch from selected history; support editing and regeneration through independent branches with inherited history preserved. |
| Model inference | Provider-neutral model discovery, selection, capability validation, generation, streaming and cancellation; first-class local and remote inference; configurable usage-based alternative and preferred subscription-backed route subject to feasibility. See D01-10, D01-12 and D01-14. |
| Provider connections | User-owned remote provider authorizations, credentials and configuration, independent of Mimir identity and data ownership. See D01-13. |
| Working-context management | Assemble application and applicable project instructions, selected conversation history, relevant managed memories and current request within model constraints; preserve trust and owner boundaries and prevent silent loss of mandatory input. Detailed selection, budgeting and serialization semantics remain to be designed. |
| Managed memory | Durable, user-scoped, Mem0-backed memory extraction, consolidation, persistence and semantic retrieval; asynchronous ingestion of eligible committed conversational turns; minimal read-only user-facing browsing. See D01-17, D01-21 and D01-25. |
| Generation execution and recovery | Durable runs, streaming responses, partial checkpoints, authoritative terminal outcomes, explicit cancellation, status lookup, reconnection/recovery and idempotent accepted-operation recovery; avoid unintended duplicate generation or chargeable replay. |
| Standalone inference | Authenticated one-shot inference outside the persistent conversation archive; temporary protected operational state for recovery; no standalone memory ingestion. See D01-18. |
| Public interfaces | One canonical backend interface serving all future clients, including resource operations, model selection, streaming and recovery. REST/SSE is the original candidate integration strategy to refine and approve in Section 6; exact contracts and versioning are deferred to detailed design. |
| Data lifecycle | Non-destructive lifecycle for canonical conversation history, managed memories and persistent user accounts; coordinated backup and consistent restoration; authorized provider connection removal and bounded operational-state retention and cleanup. See D01-25. |
| Operations | Repeatable self-hosted installation and upgrade; validated secure configuration; dependency health, structured redacted logs, operational metrics, correlation and controlled maintenance/cleanup; simple V1 infrastructure. See D01-24. |

**D01-17 — Managed-memory architecture (owner-approved, 2026-12-17).**

V1 MUST delegate memory extraction, consolidation, indexing, persistence and retrieval to the replaceable managed-memory provider, initially Mem0. Mimir owns its canonical conversation archive, authorization, ingestion coordination and working-context selection, and MUST NOT build a parallel custom memory engine in V1.

Eligible committed conversational turns are ingested asynchronously; conversation completion does not depend on memory processing completion. Retrieval and ingestion are user-scoped. Standalone, provisional, failed or inherited-only turns do not create new ingestion obligations. Detailed ordering, eligibility, trust/provenance, reconciliation and failure constraints remain subject to Sections 2, 7–8 and the backend SDD.

**D01-18 — Standalone inference (owner-approved, 2026-12-17).**

V1 MUST support one-shot inference without creating a persistent conversation or canonical message history. It supports streaming, cancellation and recovery through protected, bounded-retention operational state, and may retrieve authorized managed memories according to the context policy. Standalone inference MUST NOT enqueue managed-memory ingestion. It is not a guarantee of zero retention, incognito operation or absence of operational artifacts.

**D01-19 — Client boundaries (owner-approved, 2026-12-17).**

The canonical backend is the first development target and MUST be independently implementable and verifiable. CLI/TUI is the first intended client, with its separate SDD and implementation plan after backend design and implementation assessment. Web interface engineering is deferred. No client owns the authoritative conversation archive, managed-memory lifecycle or backend inference orchestration.

**D01-21 — Minimal user-facing managed-memory controls (owner-approved, 2026-12-17; amended by D01-25, 2026-12-21).**

V1 MUST allow an authenticated user to browse their owned managed-memory records, with no unauthorized cross-user access. Browsing is read-only. The originally approved individual memory deletion and full account-associated memory purge capabilities are superseded by D01-25 and deferred beyond V1. No manual create/edit, custom memory engine, selective forgetting, source-aware erasure or reconstruction is authorized. Provider-managed extraction, correction and consolidation remain in scope.

**D01-22 — Loopback-only inbound access in V1 (owner-approved, 2026-12-17).**

V1 MUST restrict externally accessible client-facing ingress to the deployment host's loopback interface. Private internal infrastructure communication needed for the deployment is permitted subject to approved security and deployment constraints. Direct LAN, public internet and cloud-service ingress are deferred. This does not prohibit explicitly configured outbound remote model inference.

**D01-25 — Non-destructive V1 user-data lifecycle (owner-approved, 2026-12-21).**

Mimir V1 MUST NOT expose application-level operations for permanent deletion of canonical conversation history, individual managed memories or user accounts and their associated persistent data.

Mimir MUST retain reversible conversation archiving, account disablement and provider-managed memory consolidation. Permanent user-data deletion and its associated cross-store consistency, purge and restoration mechanisms are deferred to a future version.

This decision supersedes the conflicting portions of D01-16, D01-20 and D01-21 and the previously approved SYS-FR-012 and SYS-FR-028. SYS-FR-077–SYS-FR-079 retain their identifiers but are deferred. SYS-FR-029 remains active as amended. The application is not required to reconcile deletion across the conversation archive and memory provider or enforce deletion-specific fences. Provider-internal lifecycle changes arising from extraction, correction and consolidation remain provider-owned; current managed-memory records are not an immutable archive. Conversation archiving and account disablement preserve persistent information. Archived conversation history is still available to its authorized owner, and existing managed memories may remain relevant to future inference.

The exclusion does not prohibit empty-project deletion (SYS-FR-018), explicit provider connection removal, session revocation, password management, execution-state expiration, bounded standalone-result retention, ordinary operational cleanup, or coordinated backup/restore. These operations cannot be used to implement an otherwise excluded user-data deletion or account purge. This scope choice assumes a private V1 deployment; any future change in deployment, audience or applicable obligations requires explicit review of the deletion and data-governance policy. No legal exemption is asserted by this architecture.

The approved capabilities in this section supersede conflicting historical scope exclusions. Exact interface semantics, provider selections, physical data structures, retention windows, deployment configuration and verification criteria remain subject to the subsequent architecture and SDD review, not inferred from the historical implementation or the capability table.

### 1.7 Explicit exclusions

**Approved exclusion (D01-09):** The agent harness and agentic skill extensions are beyond V1. Future support for these capabilities does not authorize their implementation in the initial release.

**Approved exclusion (D01-10):** Cloud-hosted Mimir as a family service is deferred beyond V1. Remote model inference from a self-hosted V1 is not excluded.

**Approved exclusion (D01-13):** Shared administrator-funded remote inference credentials, shared subscriptions, paid-service resale, central billing and chargeback are outside V1.

**D01-20 — Explicit V1 exclusions (owner-approved, 2026-12-17; amended by D01-25, 2026-12-21).**

| Area | Excluded from V1 |
|---|---|
| Agentic functionality | Agent harness, skill execution, autonomous agents, tool-execution workflows and MCP client/server integrations. |
| Expanded AI interaction | General-purpose document ingestion/RAG, voice/audio and multimodal interaction, collaborative conversations, truly ephemeral/zero-retention inference. |
| Client scope | Web application implementation; CLI/TUI engineering is a separate subsequent design and implementation deliverable, not a backend acceptance dependency. |
| Managed memory | Custom extraction, consolidation or indexing engine; manual memory creation/editing; natural-language selective forgetting; source-aware memory erasure/reconstruction; advanced memory revision/audit engine; conversation summarization engine; separate historical-conversation vector search; hybrid/sparse retrieval and custom reranking. Minimal read-only owner-scoped browsing is INCLUDED by D01-21 as amended by D01-25. |
| Permanent user-data deletion | Application-level permanent deletion of canonical conversation history (including individual messages and dependent branch subtrees), individual managed-memory records, full user memory purge, and permanent account deletion or associated cross-store purge, deletion fences and deletion-specific restore mechanisms are excluded by D01-25. Reversible archiving, account disablement, provider-managed consolidation, empty-project deletion and ordinary operational cleanup remain INCLUDED. |
| Inference and billing | Automatic billable provider switching; shared administrator-funded remote connections; subscription sharing; resale, central billing or chargeback; advanced GPU scheduling; additional hardware-specific inference engines (e.g., OpenVINO) unless separately approved. Fully local and remote inference remain INCLUDED. |
| Deployment and operations | Multi-host or distributed deployments/coordination, Kubernetes, LAN/public ingress, cloud-hosted family service, automated backup scheduling/retention orchestration and point-in-time recovery. Coordinated on-demand backup/restore remains INCLUDED. |
| Interface and identity | WebSocket transport, durable replay of every streamed token, public registration, enterprise identity federation for Mimir account authentication, cross-user resource sharing, and unapproved provider-specific public API extensions. User-authorized provider OAuth for inference is not enterprise Mimir authentication federation. |

For D01-22, see Section 1.6. The exclusions are product-release boundaries. They are not a commitment to a specific future version or authorization to build preparatory infrastructure solely for deferred capabilities. Potential extensions are documented without granting implementation scope under D01-23–D01-24, Sections 9 and 12.

### 1.8 Assumptions and terminology

#### 1.8.1 Product and environmental assumptions

The following consolidate the approved scope assumptions and identify dependencies to be examined in later sections. They do not establish new numerical limits, support claims, technology approvals or availability guarantees.

| Assumption or boundary | Implication and follow-up |
|---|---|
| V1 is self-hosted on one machine. | A deployment can initially serve one or more private user accounts; externally accessible client ingress is loopback-only. Evaluate host platform support, packaging, topology and internal connectivity in Sections 9–10. |
| Available local compute varies by host. | Support fully local inference and memory processing on suitable hardware; assess supported acceleration, model requirements, performance and resource bounds in Sections 3, 9 and 10. Current owner hardware is not a universal product baseline. |
| Remote inference is optional and individually authorized. | Remote operation depends on appropriate connectivity, provider availability, account authorization and applicable usage allowances; no remote credentials are required for fully local operation. Assess user-managed credentials, billing boundaries, errors and authorization in Sections 2, 6, 8 and 9. |
| Subscription-backed OpenAI usage is preferred, not yet validated for Mimir. | Verify eligibility, supported operations and integration limitations. Separately billed remote inference remains an approved V1 capability; no claim that a ChatGPT plan covers all memory or embedding operations. |
| V1 is a text-based personal assistant. | The approved capabilities cover conversation, standalone inference and managed memory; multimodal interaction and agent harness functionality are excluded. Exact message content and interface formats are detailed later. |
| Mem0 is the selected initial managed-memory provider. | Validate its compatibility with the required isolation, asynchronous ingestion, retrieval, read-only user browsing, persistence, recoverability and local operation requirements before implementation; do not infer that all required capabilities are already proven. |
| Provider frameworks have different native capabilities and storage representations. | Preserve independent provider-neutral boundaries and account for capability differences and controlled replacement/migration. V1 does not require a universal migration engine or runtime hot swapping. |
| User-owned persistent information is distinct from data transferred to a selected remote model. | Local-first does not guarantee that remote inference processes data only locally. Explicit provider authorization and trust/data-handling requirements apply. |
| Deployment simplicity is an architectural driver. | Prefer only the infrastructure needed for approved V1 functionality and quality attributes. The historical Docker Compose, Ollama, PostgreSQL and Qdrant choices remain inputs to Section 9 review rather than technology approvals by implication. |
| User-facing clients are independently designed. | The backend must support and be verifiable through its canonical interface without completed CLI/TUI or web clients. CLI/TUI is the first intended client; web implementation is deferred. |

#### 1.8.2 Canonical terminology

These definitions establish a common vocabulary for later requirements, not physical data schemas or software interface signatures. Use them consistently throughout the SAD and downstream SDDs; where a more detailed domain definition is required, refine it in the canonical design section without changing the approved scope.

| Term | Meaning |
|---|---|
| Mimir system | The self-hostable personal AI assistant as a whole, including its owned software, user-facing integration boundary and necessary provider/infrastructure integrations. |
| Backend service | The canonical Mimir-owned service responsible for authoritative application behavior, conversation management, access control, working-context management, inference orchestration and managed-memory integration. |
| Mimir user account | Individual identity and resource-ownership boundary within Mimir, distinct from credentials or identities at external inference providers. |
| Deployment administrator | Operator responsible for authorized deployment, account provisioning, configuration and maintenance; distinct from user-owned remote inference authorization. |
| Deployment | An installed and configured operating instance of the Mimir system and its required infrastructure; V1 is single-host with loopback-only client ingress. |
| Local-first | User-controlled, self-hostable Mimir with authoritative persistent information managed by the deployment and explicit choice of local or remote model processing. |
| Fully local operating mode | Operation of approved core functionality using local model workloads and locally managed persistence, without requiring remote inference authorization or remote model calls during such operation. |
| Local inference | Model execution on locally hosted compute. It is a first-class capability and is distinct from where a client connects to Mimir. |
| Remote inference | Model execution by an explicitly configured and authorized external model provider; may involve subscription-backed or usage-based billing. |
| Inbound client access | A client connection to Mimir's service interface. V1 restricts externally accessible client ingress to host loopback, independently of permitted outbound model requests. |
| Inference provider/runtime | A system or service executing model operations, whether locally or remotely hosted; its native implementation is encapsulated behind the inference boundary. |
| Provider connection | A configured and authorized relationship with an inference provider, including the relevant access and billing authorization when remote. It is not a Mimir account or an inference model. |
| Model | An identifiable model used for a particular model workload; model-specific capabilities and limits may differ within or across providers. |
| Model workload | A purpose for model execution, such as conversational generation, memory extraction/consolidation or embedding generation. These concerns are independently considered in the architecture, without assuming a common provider or billing route. |
| Conversation archive | The authoritative persisted record of user-owned conversations and their message history, separate from derived managed memory. |
| Project | An optional user-owned organizational grouping for conversations, with applicable instructions and a soft memory relevance signal; not an independent tenant. |
| Conversation | A persisted, user-owned sequence of visible message history, possibly associated with a project and possibly derived from a branch. |
| Message revision | An immutable version of message content in the conversation archive. The exact identity, ordering and storage model are defined later. |
| Conversation branch | A distinct conversation derived from an approved point in another conversation's visible history, retaining its inherited history and allowing independent subsequent work. |
| Conversational turn | An interaction involving a user request and an assistant outcome, with eligibility for memory ingestion established only by the approved committed-turn policy. |
| Managed memory | Durable user-scoped knowledge extracted and consolidated from eligible interactions by the memory provider; not synonymous with a transcript or vector representation. |
| Managed-memory provider | Replaceable implementation responsible for the memory lifecycle, including extraction, consolidation, correction, persistence, indexing and retrieval; Mem0 is the initial V1 provider. |
| Memory ingestion | Processing an eligible source interaction through the managed-memory boundary to allow the provider to extract or consolidate knowledge. |
| Memory retrieval | Selection of relevant authorized managed-memory records for application use, especially working-context assembly. |
| Embedding | A vector representation of information used for applicable semantic retrieval; not itself the authoritative conversation record or necessarily the entire managed-memory record. |
| Working context | Transient, request-specific model input assembled from instructions, authorized selected history, relevant managed memory and the current user request, within applicable model constraints. |
| Generation run | An identifiable execution of an accepted model request with durable operational state and an authoritative outcome, independent of whether a client remains connected. |
| Standalone inference | A recoverable one-shot run outside persistent conversation history, with bounded protected operational retention and no managed-memory ingestion. It is not zero-retention or incognito inference. |
| Non-destructive V1 user-data lifecycle | Persistent user accounts and canonical conversation history are retained; managed memory remains provider-maintained and user-browsable without application-level deletion. Reversible archiving and account disablement are distinct from permanent deletion (D01-25). |
| Provider replaceability | Ability to substitute an alternative provider implementation behind its own architectural boundary subject to capability, operational and data-migration validation, without fundamental redesign of the system's core responsibilities. |
| Subsystem | Major logical system responsibility; not necessarily an independently deployed service. |
| Deployable unit | A software artifact or process that can be deployed as a unit; not necessarily equivalent to a logical subsystem or software component. |
| Software component | An internal engineering responsibility and boundary whose detailed design belongs in the applicable SDD. |

#### 1.8.3 Section 1 closure

The finalized scope integrates the approved D01-09–D01-25 decisions. The problem statement, intended-user description, scenarios and vocabulary consolidate that baseline without introducing additional capability approvals. No unresolved product-scope decision prevents beginning Section 2. Questions of exact functional semantics, measurable quality attributes, technology feasibility, architecture, security and implementation remain assigned to subsequent sections; they are not resolved by omission. If later exploration exposes a conflict or requires a scope revision, apply Section 0 change control.



## 2. Functional Requirements

**Status:** Owner-approved and finalized at the functional-requirement level, 2026-12-22. Sections 2.1–2.3 approved on 2026-12-17; Section 2.4 approved on 2026-12-18; Section 2.5 approved and Sections 2.1–2.2 reconciled with D01-25 on 2026-12-21. Sections 2.6–2.9 approved on 2026-12-22. See Section 2 closure: 150 active V1 requirements and five explicitly deferred identifiers.

This section specifies independently verifiable functional requirements derived from the approved Section 1 baseline. Requirement identifiers are stable and canonical here. Explicitly deferred identifiers remain reserved for traceability and carry no active V1 implementation or acceptance obligation; they MUST NOT be reused or interpreted as authorization to implement the deferred capability. Allocation identifies the system-level responsibility; detailed component allocation and acceptance evidence are established in subsequent architecture, SDD and verification development. Approval of a requirement does not constitute implementation or verification evidence. Pending headings do not authorize additional capabilities.

### 2.1 Identity and accounts

**Status:** Owner-approved, 2026-12-17; amended by D01-25, 2026-12-21. SYS-FR-001–SYS-FR-013 were originally approved; SYS-FR-012 is now deferred, leaving twelve active V1 requirements.

The requirements below are the canonical identity and account functional baseline. They reconcile the original Mimir V1 decision ledger and historical identity, authentication, session renewal and deletion designs (T04, T08, T09, T24 and T35) against Section 1; the historical artifacts are evidence of prior design intent, not independent authorization to implement their technical details.

#### SYS-FR-001 — User resource isolation

- **Requirement:** Mimir MUST prevent unauthorized access to resources owned by other users.
- **Applicability:** All user-scoped operations, including conversations, projects, memories, execution state and provider connections.
- **Rationale:** Foundational multi-user isolation established by D01-11 and D01-13.
- **Allocation:** Backend service and integrated data providers; detailed enforcement and ownership allocation in Sections 7–8 and the backend SDD.
- **Verification:** Attempt cross-user reads, mutations, streaming subscriptions, memory retrieval and provider credential usage. Verify denial and absence of unintended data disclosure.

#### SYS-FR-002 — Persistent user identity

- **Requirement:** Mimir MUST maintain a unique, persistent identity for each provisioned user account, independent of mutable profile information and external inference-provider identities.
- **Applicability:** All user accounts and user-owned resources.
- **Rationale:** Stable ownership must survive changes in preferences, credentials and provider connections (D01-11, D01-13, D01-16).
- **Allocation:** Backend service; detailed identity representation and persistence in Sections 7–8 and the SDD.
- **Verification:** Modify permitted user profile and provider configuration information; verify that ownership and resource associations remain unchanged.

#### SYS-FR-003 — Administrative account provisioning

- **Requirement:** Mimir MUST provide an authorized mechanism for initial account provisioning and creation of additional private user accounts. Unauthenticated public account registration MUST NOT be supported in V1.
- **Applicability:** Initial deployment and subsequent account creation.
- **Rationale:** Preserve the intentionally private and self-hosted product model (D01-16, D01-20, D01-22, D01-24).
- **Allocation:** Backend service and deployment administration; operator interface and authorization mechanism to be established in Sections 2.9, 8, 10–11 and the SDD.
- **Verification:** Provision initial and additional accounts; reject unauthorized provisioning and conflicting login identities.

#### SYS-FR-004 — Independent Mimir authentication

- **Requirement:** Mimir MUST authenticate users using their own Mimir account credentials before granting access to protected application capabilities. Authentication MUST NOT depend on authorization with an external inference provider.
- **Applicability:** All protected client interactions.
- **Rationale:** Preserve local operation and independence from external AI services (D01-10–D01-14, D01-16).
- **Allocation:** Backend service; detailed security and interface mechanisms in Sections 6 and 8 and the SDD.
- **Verification:** Authenticate using valid and invalid local credentials, including in an environment without remote provider connectivity.

#### SYS-FR-005 — Personal account inspection and preferences

- **Requirement:** Mimir MUST allow authenticated users to inspect their own account information and modify supported personal profile information. Profile modifications MUST NOT change resource ownership or grant additional privileges.
- **Applicability:** Authenticated account owners.
- **Rationale:** Support personal configuration and a consistent user identity across clients (D01-11, D01-16, D01-19).
- **Allocation:** Backend service; exact profile fields and interface semantics in the downstream design; provider preferences and connection configuration addressed separately in Section 2.3.
- **Verification:** Retrieve and modify permitted profile attributes; reject modifications to protected identity and authorization attributes.

#### SYS-FR-006 — Persistent authenticated sessions

- **Requirement:** Mimir MUST establish a persistent, server-authoritative authenticated session following successful authentication. A valid session MUST remain usable across supported client restarts and ordinary backend restarts.
- **Applicability:** Successfully authenticated users and valid sessions.
- **Rationale:** Provide continuity of access without requiring authentication for every invocation (D01-15–D01-16).
- **Allocation:** Backend service; client-side credential persistence is assigned to future client SDDs.
- **Verification:** Authenticate, restart the backend and client independently, and verify that a valid session remains usable.

#### SYS-FR-007 — Session expiration and silent renewal

- **Requirement:** Mimir MUST enforce both an inactivity expiration limit and an absolute session lifetime. Eligible authenticated activity MUST extend the inactivity lifetime without exceeding the absolute limit.
- **Applicability:** Active authenticated sessions.
- **Rationale:** Balance seamless access with bounded credential lifetime (D01-15–D01-16).
- **Allocation:** Backend service; exact expiration policy, eligible activity, time boundaries and implementation constraints to be specified in Section 8 and the SDD.
- **Verification:** Exercise activity, inactivity, expiration and concurrent requests across the applicable session lifetime boundaries.

#### SYS-FR-008 — Session inspection and concurrent use

- **Requirement:** Mimir MUST allow clients to inspect their authenticated session's validity and expiration information without disclosing secret credential material. Concurrent authorized clients MUST NOT invalidate each other merely through session inspection or eligible renewal.
- **Applicability:** Authenticated client sessions.
- **Rationale:** Support reliable concurrent CLI usage and predictable reauthentication (D01-15–D01-16, D01-19).
- **Allocation:** Backend service; detailed session contract and concurrency mechanisms in Sections 6 and 8 and the SDD.
- **Verification:** Inspect and renew sessions concurrently; verify consistent validity, ownership and expiration behavior without race-induced invalidation.

#### SYS-FR-009 — Logout and session revocation

- **Requirement:** Mimir MUST allow an authenticated session to be explicitly revoked. Revoked or expired sessions MUST NOT regain validity through subsequent use or renewal.
- **Applicability:** Active, expired and revoked sessions.
- **Rationale:** Provide explicit control over authenticated access (D01-11, D01-16).
- **Allocation:** Backend service; client-side removal of its local credential belongs in the future client SDD; detailed revocation semantics in Sections 6 and 8.
- **Verification:** Revoke a session and attempt subsequent authentication through the previous session credential; verify rejection. Confirm that unrelated independent sessions remain unaffected by ordinary logout.

#### SYS-FR-010 — Account disablement and reactivation

- **Requirement:** Mimir MUST support authorized account disablement and reactivation. Disablement MUST revoke active sessions and prevent new authenticated account activity. Reactivation MUST require fresh authentication and MUST NOT reactivate previously revoked sessions.
- **Applicability:** Administratively managed user accounts.
- **Rationale:** Allow an administrator to suspend an account without destroying its persistent information (D01-11, D01-16; reactivation clarified and approved in Section 2.1 review).
- **Allocation:** Backend service and deployment administration; execution and memory-work lifecycle on disablement to be reconciled in Sections 2.6, 2.8 and 8.
- **Verification:** Disable an account with active sessions; verify access denial and rejection of new login. Reactivate it and verify that only newly established sessions are accepted.

#### SYS-FR-011 — Password management and recovery

- **Requirement:** Mimir MUST support authenticated password changes and an authorized administrative password-reset mechanism. Replacing an account password MUST invalidate its previously established sessions.
- **Applicability:** Local Mimir authentication credentials.
- **Rationale:** Provide practical credential recovery and security maintenance without requiring external identity infrastructure (D01-16, D01-20, D01-24; explicitly expanded in Section 2.1 review).
- **Allocation:** Backend service and deployment administration; precise verification of authority, credential policies and recovery mechanisms in Section 8 and the SDD.
- **Verification:** Change and reset passwords; verify that previous credentials and established sessions are no longer accepted, while the new credential permits authentication.

#### SYS-FR-012 — Account deletion initiation

- **Requirement:** Deferred by D01-25 (2026-12-21); no active V1 implementation obligation.
- **Applicability:** Future-version design only; the originally approved intent was authorized initiation of permanent account deletion with access revocation and an account purge lifecycle.
- **Rationale:** Account disablement and reactivation (SYS-FR-010) preserve access control without requiring irreversible user-data removal. D01-25 excludes the destructive capability from V1.
- **Allocation:** Deferred; no V1 component, endpoint, purge workflow or deletion-specific infrastructure is assigned.
- **Verification:** No positive V1 acceptance obligation for this identifier; verify exclusion through D01-25. Retain the identifier for future review.


#### SYS-FR-013 — Separation of application and provider identities

- **Requirement:** Mimir MUST maintain external inference-provider authorization independently of Mimir account authentication. A user's external provider connection MUST be associated with that Mimir user's authorized ownership boundary. Connecting, disconnecting or changing an inference provider MUST NOT change the user's Mimir identity or ownership of existing information.
- **Applicability:** User-owned external inference-provider connections.
- **Rationale:** Preserve inference independence, individual billing responsibility and the fully local operating mode (D01-10–D01-14, D01-23).
- **Allocation:** Backend service and inference-provider integration boundary; provider connection lifecycle and credential behavior in Section 2.3; trust and protection in Section 8.
- **Verification:** Connect, disconnect and replace a provider connection; verify unchanged Mimir account identity, preserved resource ownership, and denial of cross-user credential access.

#### Reviewed identity and account policies

These policy dispositions clarify the approved requirements from the Section 2.1 review. They retain the selected historical direction and the proposed lifecycle clarifications without approving exact interfaces or security mechanisms.

| Policy | Disposition and requirement relationship |
|---|---|
| Identity | Stable internal owner identity, distinct from login name, profile attributes and external provider identity (SYS-FR-002, SYS-FR-013). Exact identity format and schema pending. |
| Provisioning | Retain local administrative account provisioning through restricted maintenance operations; no public registration or requirement for an administrator-facing web console or public administrative HTTP API (SYS-FR-003). Exact operator authentication, authority and interface pending. |
| Authentication | Retain local Mimir username/password authentication in V1, independently of external provider authorization (SYS-FR-004). Detailed credential policies and verification mechanisms pending. |
| Session continuity | Retain server-controlled persistent sessions with implicit sliding idle renewal bounded by an absolute lifetime. Carry forward the original 30-day inactivity and 90-day absolute expiration as the initial policy for Section 8 review; exact configuration constraints, renewal eligibility, expiration boundaries and whether any permitted policy variations exist remain to be specified (SYS-FR-006–SYS-FR-008). Implicit renewal does not require continually rotating and redistributing client credentials. |
| Logout | Ordinary logout revokes the associated session. Other independent sessions are unaffected; clients using the same revoked session are no longer authorized. Detailed reauthentication and transport behavior pending (SYS-FR-009). |
| Disablement/reactivation | Suspend access without destroying persistent information; disablement invalidates existing sessions, and reactivation requires a new authenticated session (SYS-FR-010). Behavior of already accepted generation and memory work requires explicit reconciliation. |
| Password administration | Include authenticated password change and restricted administrator-assisted reset; replacement invalidates prior sessions. Email/SMS recovery and third-party identity recovery workflows are outside this V1 policy (SYS-FR-011). |
| Account deletion | Deferred by D01-25 (SYS-FR-012). V1 supports account disablement/reactivation and session revocation, not permanent account deletion or an administrative account purge. |
| Provider identity | Connecting to or disconnecting from a remote provider never replaces the canonical Mimir user identity. Remote entitlement and charges remain user-owned. A fully local user requires no remote provider credential (SYS-FR-013, D01-13–D01-14). |

#### Deferred design decisions and downstream dependencies

| Concern | Assigned design boundary |
|---|---|
| User-owned provider connections, supported authentication methods and connection lifecycle | Section 2.3; Sections 6 and 8; provider integration and security design in the backend SDD. |
| Treatment of already accepted generation runs and background memory jobs following disablement or credential replacement | Sections 2.6 and 2.8 and the backend runtime/data lifecycle design; no assumption that an in-flight external call can be undone. |
| Account deletion and cross-store purge, deletion-specific fences and restore safety | Deferred beyond V1 by D01-25; no downstream V1 design or implementation obligation. Coordinated non-destructive backup/restore remains in Sections 2.8 and 7–8, 11. |
| Password hashing and policy, session credential representation, protection, expiration/renewal details, revocation mechanics, authentication throttling, database tenant enforcement, administrator authorization and account disablement safeguards | Section 8 and relevant backend SDD sections. Historical Argon2id, hashed opaque bearer sessions, and PostgreSQL RLS are review inputs, not selected by the functional requirements alone. |
| Exact HTTP and streaming authentication contracts, typed error semantics and browser transport/CSRF requirements for the future web client | Sections 6 and 8, backend API/contract design, and the future client SDDs. |
| Client credential storage | Future client SDDs; retain historical platform keyring and protected-file fallback as inputs to review, not backend implementation requirements. |

The deployment administrator is a trusted infrastructure operator. Application-level authorization and isolation requirements do not imply that a compromised host or unrestricted host administrator cannot access underlying infrastructure. Establish the explicit trust model and administrative safeguards in Section 8.

Section 2.1 is complete at the functional-requirement level. None of the deferred mechanisms is resolved by omission. Begin the next functional domain at SYS-FR-014. Implementation and verification remain pending.

### 2.2 Conversation management

**Status:** Owner-approved, 2026-12-17; amended by D01-25, 2026-12-21. SYS-FR-014–SYS-FR-029 were originally approved; SYS-FR-028 is now deferred and SYS-FR-029 revised, leaving fifteen active V1 requirements.

The following requirements govern user-owned projects, persistent conversations, immutable visible history, independent conversation branching, concurrency and archive lifecycle. They reconcile the two historical Mimir design archives, especially the reconciled `docs/decisions/FINAL_V1.md`, backend architecture and database design, public contracts, and T05, T06, T10, T11, T25, T26 and T36 briefs. Historical mechanisms and public schemas are design review inputs, not authorization to implement them unchanged. The current Section 1 and Section 2.1 baseline governs in case of historical conflict.

#### SYS-FR-014 — Project management

- **Requirement:** Mimir MUST allow authenticated users to create, retrieve, list and modify their own projects. Each project MUST have a stable identity and remain within the ownership boundary of its creating user.
- **Applicability:** All user-owned projects.
- **Rationale:** Projects provide optional organization within the private user ownership boundary, rather than introducing a separate tenant (D01-11, D01-16, SYS-FR-001–SYS-FR-002).
- **Allocation:** Backend conversation and project management; detailed data and interface design in Sections 6–8 and the backend SDD.
- **Verification:** Create, retrieve, list and modify projects, including an empty project; verify stable identity, persistence and denial of unauthorized access.

#### SYS-FR-015 — Project-specific instructions

- **Requirement:** Mimir MUST allow authenticated users to define, modify and remove instructions associated with their own projects. Applicable project instructions MUST be considered when assembling the working context for subsequent conversational inference requests.
- **Applicability:** Inference associated with a project.
- **Rationale:** Support project-specific assistant behavior without changing earlier history (D01-16); close the historical omission of instructions from the public project schemas.
- **Allocation:** Project management and Section 2.4 — Context management; precise instruction inclusion, precedence, capture and budget rules in the context design and backend SDD.
- **Verification:** Set, modify and remove project instructions; verify application to subsequent inference without changing historical messages.

#### SYS-FR-016 — Persistent conversation creation

- **Requirement:** Mimir MUST allow authenticated users to create independently identifiable, persistent conversations, with or without an associated project, without requiring immediate model inference.
- **Applicability:** All persistent conversations, including initially empty conversations and branch creation.
- **Rationale:** Decouple creating an organizational resource from performing model inference or memory ingestion (D01-16, D01-18).
- **Allocation:** Backend conversation management; interface and operation identity details in Sections 2.6, 6–7 and the backend SDD.
- **Verification:** Create and retrieve initially empty conversations with and without a project and verify no inference or memory ingestion is initiated solely by creation.

#### SYS-FR-017 — Conversation project association and reassignment

- **Requirement:** Mimir MUST allow an authenticated user to associate, reassign or unassign their own conversations from their own projects. Each conversation MUST be associated with at most one project. Changes in project association MUST NOT alter historical messages, branch lineage, existing managed memories or the project associations of other conversations.
- **Applicability:** Existing active or archived conversations.
- **Rationale:** Preserve flexible user-owned organization independently of historical information and branch identity (D01-16, SYS-FR-001, SYS-FR-002).
- **Allocation:** Conversation and project management; context management in Section 2.4; information and authorization boundaries in Sections 7–8.
- **Verification:** Reassign and unassign ordinary and branched conversations, including archived conversations; reject unauthorized destinations; verify unchanged history, ownership, lineage, descendant associations and existing memories.

#### SYS-FR-018 — Project deletion

- **Requirement:** Mimir MUST allow an authenticated user to delete their own empty projects. Mimir MUST reject deletion of a project while any conversation remains associated with it. Project deletion MUST NOT implicitly delete conversations or managed memories.
- **Applicability:** User-initiated deletion of an owned project; archived conversations also count as associated conversations.
- **Rationale:** Avoid implicit data loss or detachment caused by a project-level operation; clarify historically underspecified deletion semantics (D01-16, SYS-FR-017).
- **Allocation:** Project management and Section 2.8 — Data lifecycle; atomic integrity and authorization in Sections 7–8 and the backend SDD.
- **Verification:** Reject deletion when active or archived conversations remain associated; permit deletion after all associations have been removed; verify preservation of unaffected conversations and existing memories. Exercise competing project association and deletion operations.

#### SYS-FR-019 — Conversation metadata and discovery

- **Requirement:** Mimir MUST allow authenticated users to retrieve and modify supported metadata for their own conversations and discover conversations through deterministically ordered, bounded result sets.
- **Applicability:** All persistent conversations.
- **Rationale:** Enable independently developed clients to discover, select and resume owned conversations without implementing authoritative server-side ordering themselves (D01-16, D01-19).
- **Allocation:** Backend conversation management and Section 2.7 — Client interaction; exact filters, activity ordering, page bounds, pagination and metadata contracts in Sections 6–7 and the backend SDD.
- **Verification:** Retrieve, rename, filter by project and archive status, and paginate conversations with consistent documented ordering; verify access isolation.

#### SYS-FR-020 — Canonical conversation history

- **Requirement:** Mimir MUST maintain an authoritative, deterministically ordered history of messages for every persistent conversation. The system MUST allow authorized retrieval of the complete visible history, including any inherited branch history, without silently omitting messages.
- **Applicability:** All persistent conversations, including nested branches.
- **Rationale:** Preserve the full conversation archive independent of model context limits and client implementation (D01-16, D01-19).
- **Allocation:** Backend conversation management and Section 7 — Data and information architecture; interface and pagination details in Section 6 and the backend SDD.
- **Verification:** Retrieve the complete ordered history of ordinary and nested branched conversations across multiple pages; verify exact inherited content and that context selection does not truncate the retrievable archive.

#### SYS-FR-021 — Durable message persistence

- **Requirement:** Mimir MUST durably retain an accepted conversational user message before initiating its associated inference. Successfully completed conversational inference MUST produce an authoritative assistant message. Provisional output MUST NOT be represented as a successfully completed assistant message.
- **Applicability:** Persistent conversational inference.
- **Rationale:** Maintain authoritative conversational evidence despite transport or model failures and distinguish committed content from execution checkpoints (D01-16, D01-17).
- **Allocation:** Conversation management and Section 2.6 — Execution management; archive/finalization and checkpoint semantics in Sections 7, 11 and the backend SDD.
- **Verification:** Exercise successful, failed, cancelled and interrupted generations; verify prior persistence of accepted user messages, correct successful assistant messages and no false successful message from partial output.

#### SYS-FR-022 — Conversation archiving and restoration

- **Requirement:** Mimir MUST allow authenticated users to archive and subsequently restore their own conversations without losing historical messages, branch relationships or managed memories.
- **Applicability:** User-owned persistent conversations.
- **Rationale:** Provide reversible organization distinct from permanent deletion (D01-16); preserve independent branches and memory lifecycle.
- **Allocation:** Conversation management and execution management; detailed transition, filtering and conflict semantics in Sections 2.6, 2.7, 6–7 and the backend SDD.
- **Verification:** Archive and restore conversations; verify they are excluded from default active discovery, history remains accessible, applicable metadata/reassignment is supported, new inference and branching require restoration, active runs reach terminal state first, and descendants remain unchanged.

#### SYS-FR-023 — Independent conversation branching

- **Requirement:** Mimir MUST allow an authenticated user to create a distinct conversation derived from a selected point in the visible history of an owned conversation. The new conversation MUST preserve the exact inherited history through the selected branch point and MUST evolve independently of the source conversation.
- **Applicability:** All active conversations, including existing branches.
- **Rationale:** Retain immutable inherited content and alternate conversation paths while allowing independent subsequent work (D01-16).
- **Allocation:** Backend conversation management and Section 7; exact branch anchor validity, storage, identity and concurrency design in the backend SDD.
- **Verification:** Create ordinary and nested branches at chosen visible historical points; verify distinct conversation identity, initially inherited project association, unchanged inherited content, independent subsequent changes, and no inference initiated by ordinary branch creation.

#### SYS-FR-024 — Historical user message editing

- **Requirement:** Mimir MUST support editing previously submitted user messages by creating an independent conversation branch containing the exact historical prefix preceding the selected message and the replacement user message. The original conversation MUST remain unchanged.
- **Applicability:** Eligible user messages in visible history of an active owned conversation.
- **Rationale:** Allow correcting or revisiting a past user request without rewriting the original history or descendants (D01-16, SYS-FR-023).
- **Allocation:** Conversation management and inference execution; branch acceptance, replacement submission and inference authorization semantics in Sections 2.6, 6–7 and the backend SDD.
- **Verification:** Edit an eligible historical user message; verify exact prefix exclusion of the original selected message and later suffix, replacement content and unchanged original/descendant histories; ensure replacement generation requires explicit authorization.

#### SYS-FR-025 — Assistant response regeneration

- **Requirement:** Mimir MUST allow an authenticated user to regenerate an existing assistant response by creating an independent conversation branch from the historical context preceding that response and executing a new, explicitly authorized generation. The original assistant response and its conversation MUST remain unchanged.
- **Applicability:** Successfully completed, eligible assistant responses in an active owned conversation.
- **Rationale:** Enable alternative responses without overwriting historical evidence or implicitly replaying failed or potentially chargeable inference (D01-12–D01-16, SYS-FR-023).
- **Allocation:** Conversation management, Section 2.3 — Model inference and Section 2.6 — Execution management; historical input association, model authorization and operation contract in the backend SDD.
- **Verification:** Regenerate a selected completed assistant response; verify correct associated historical user input, new conversation and execution identity, correct inherited prefix, unchanged original response/history and explicit authorization of the selected provider route.

#### SYS-FR-026 — Concurrent conversation integrity

- **Requirement:** Mimir MUST preserve conversation consistency when multiple authenticated clients access or modify the same conversation concurrently. Conflicting modifications based on outdated conversation state MUST NOT silently overwrite newer accepted changes.
- **Applicability:** Concurrent conversation mutations and generation submissions.
- **Rationale:** Prevent lost updates, inconsistent branch snapshots and ambiguous message interleaving without serializing all independent conversations (D01-16, SYS-FR-008).
- **Allocation:** Conversation management, Section 2.6 — Execution management and Section 7; exact version guards, conflict responses, locking and state transitions in the backend SDD.
- **Verification:** Submit competing metadata changes, branch operations and generation requests; verify rejection or safe resolution of stale/conflicting updates and preservation of canonical history; verify at most one nonterminal generation per conversation and independent bounded concurrency across conversations.

#### SYS-FR-027 — Idempotent conversation operations

- **Requirement:** Mimir MUST prevent unintended duplicate projects, conversations, branches and associated generation operations when an already accepted creation request is retransmitted within its supported operation recovery lifecycle.
- **Applicability:** Project creation, conversation creation, branching, editing and regeneration.
- **Rationale:** Support reliable client recovery without duplicate resources, execution or potential remote-provider charges (D01-12, D01-16).
- **Allocation:** Conversation management and Section 2.6 — Execution management; identities, recovery/expiry, conflicting reuse and contract details in Sections 6–7 and the backend SDD.
- **Verification:** Simulate lost acknowledgements and repeated requests; verify recovery of the original accepted operation without duplicate resources or executions; exercise conflicting reuse and expiration under the approved downstream operation recovery policy.

#### SYS-FR-028 — Conversation and dependent-branch deletion

- **Requirement:** Deferred by D01-25 (2026-12-21); no active V1 implementation obligation.
- **Applicability:** Future-version design only; the originally approved intent was permanent deletion of an owned conversation and its dependent descendant branches, with inaccessibility on acceptance and eventual purge.
- **Rationale:** Reversible conversation archiving (SYS-FR-022) preserves history and independent branches without introducing cross-store deletion consistency obligations. D01-25 excludes the destructive capability from V1.
- **Allocation:** Deferred; no V1 component, endpoint, purge workflow or deletion-specific infrastructure is assigned.
- **Verification:** No positive V1 acceptance obligation for this identifier; verify exclusion through D01-25. Retain the identifier for future review.


#### SYS-FR-029 — Independence of conversation and managed-memory lifecycles

- **Requirement:** Mimir MUST maintain the conversation archive independently of managed memory. Archiving, branching or reassigning conversations MUST NOT implicitly modify or delete previously created managed memories. Inherited conversation history MUST NOT, by itself, create additional memory ingestion obligations.
- **Applicability:** All conversation lifecycle operations and associated memory processing.
- **Rationale:** Preserve durable personal memory as a distinct managed information lifecycle, avoiding duplicate ingestion of inherited content (D01-16, D01-17, D01-21, D01-25).
- **Allocation:** Conversation management, Section 2.5 — Long-term memory and Section 2.8 — Data lifecycle; precise eligibility, coordination and provider capabilities in the backend SDD.
- **Verification:** Exercise archive/restore, branch creation and reassignment; verify unchanged existing managed memories and absence of inherited-only ingestion obligations. Verify archiving preserves accessible authorized history and does not suppress retrieval of otherwise relevant existing memories.

#### Reviewed behavioral policies and design boundaries

These dispositions record the reviewed functional interpretations of SYS-FR-014–SYS-FR-029. The exact contracts, representations, transitions, transaction boundaries and operational limits remain assigned to downstream design. Examples clarify the approved behavior; they do not independently approve capabilities.

| Concern | Reviewed policy and requirement relationship |
|---|---|
| Project organization | Projects have stable identity, name, optional description and optional instructions. Associated conversations may be listed; a project may be empty. Projects are not separate tenants. Nested, shared and collaborative projects are not V1 requirements (SYS-FR-014–SYS-FR-015). |
| Project instructions | Changes affect subsequent conversational inference under the applicable project's context policy, not historical archive contents or previous responses. Instruction snapshot timing, precedence, trust and budgeting remain for Section 2.4 (SYS-FR-015). |
| Conversation creation | Explicit conversation creation may be empty and may optionally associate an owned project; it MUST NOT itself invoke inference or enqueue ingestion. Ordinary branch creation follows the separate branch rules. Standalone inference does not create a persistent conversation (SYS-FR-016, SYS-FR-023, D01-18). |
| Project association | A conversation belongs to zero or one own project. Assign, move and unassign are metadata changes, independent of branch lineage. Future requests use the applicable current association; earlier archive, existing memories and descendants are not rewritten. The project relevance hint is soft, not a memory partition (SYS-FR-017, D01-16). |
| Project deletion | Reject nonempty project deletion, including projects with archived conversations. Require explicit reassignment or unassignment of associated conversations before project deletion. No automatic detach or cascade; define the race with new association and in-progress deletion in the downstream design (SYS-FR-018). |
| Conversation discovery | Support stable individual lookup, rename, project filtering, active/archived distinction, bounded listing and deterministic recent-activity ordering. The exact definition of activity, tie-breaking, pagination and consistency policy remain pending; no semantic history search or automatic title generation required (SYS-FR-019–SYS-FR-020). |
| Archive versus working context | The backend returns the complete visible ordered history, including immutable inherited prefixes. Model context limits govern working-context selection, not access to the full archive. Clients MUST NOT be responsible for reconstructing branch lineage to retrieve canonical history (SYS-FR-020). |
| Message persistence | Accepted conversational user content persists before associated inference starts and remains visible on execution failure. Successful final assistant content is authoritative; streamed provisional content and interrupted partial checkpoints are execution artifacts, not successful messages. Finalization/ingestion coordination is specified in Sections 2.5–2.6 (SYS-FR-021). |
| Conversation archiving | Reversible, non-destructive archive state; hide archived conversations from default active discovery while allowing authorized history access, reassignment and restoration. Restore before new inference, historical editing, regeneration or branching. An existing generation must reach a terminal state before archiving; archive is not an implicit cancellation. Archiving a parent does not archive descendants. Exact metadata mutations, active-run conflict responses and races remain downstream (SYS-FR-022). |
| Branch identity and content integrity | A branch is a distinct conversation with an immutable exact visible historical prefix; nested branches are supported. The new branch initially inherits the source project and is independent thereafter. Ordinary branch creation starts no inference and creates no inherited-only ingestion obligation. Physical snapshot representation and validity rules are not fixed by this functional requirement (SYS-FR-023). |
| Historical editing | Direct historical assistant message modification is not a V1 capability. For an eligible user message, derive a new conversation with the history strictly preceding the selected message and its replacement; do not inherit the original selected message or later suffix. Any replacement response generation requires explicit authorization; the exact operation composition remains downstream (SYS-FR-024). |
| Regeneration | Explicitly authorized new generation for a selected eligible completed assistant response, using its actual associated historical user input. Create an independent conversation with exact history preceding that response; do not mutate the original or infer the triggering input from adjacency alone. Regeneration is not hidden recovery or automatic paid fallback; current provider authorization, context and model selection remain governed by Sections 2.3–2.6 (SYS-FR-025). |
| Concurrency | Retain optimistic concurrency control as the initial architectural direction, with a conversation version distinct from historical message version and conversation identity; detailed mechanisms require further design. At most one nonterminal generation per conversation; independent conversation concurrency is allowed within approved resource bounds (SYS-FR-026). |
| Idempotence | Request retransmission within the supported operation recovery lifecycle must not create duplicate accepted resources or execution/chargeable replay. Exact operation coverage, keys, replay identities, request fingerprints and expiry rules belong in Section 2.6 and the backend SDD (SYS-FR-027). |
| Permanent conversation deletion | Deferred by D01-25 (SYS-FR-028); neither a conversation nor its branch subtree can be permanently deleted through a V1 application operation. Reversible archiving remains available (SYS-FR-022). |
| Memory boundaries | Archive and managed-memory lifecycle are distinct. New eligible committed turns may be ingested, including a new completed response on a branch with inherited input under Section 2.5 eligibility rules, but inherited-only history is not new ingestion. Existing memories remain unchanged by ordinary archive operations. User-initiated memory deletion and account purge are deferred by D01-25; provider-managed consolidation remains in scope (D01-17, D01-21, SYS-FR-029). |

##### Conceptual history and version model

Distinguish conversation identity (an independent history), immutable message content identity (an exact historical message version) and conversation version (concurrent change control). A normal append does not create a new conversation; branching, historical user editing and regeneration do. A branch freezes inherited content at the selected point, including from a nested branch. These logical properties do not imply a particular number of database tables, revision numbering scheme, physical copying strategy or SQL transaction implementation.

Example: C1 contains M1, M2, M3, M4. A branch C2 after M2 has the inherited prefix M1, M2 and can independently append M5, M6. Editing M3 produces an independent history with the prefix M1, M2, replacement user message M3-prime and, following authorized generation, a new assistant response. Regeneration preserves the original assistant answer and derives a new branch using the corresponding prior user input. Identifiers in these examples are illustrative, not prescribed IDs or ordinals.

The historical immutable-revision/reference-snapshot model remains a candidate for information architecture and SDD review. Do not require its exact physical representation, introduce a mutable shared history, or silently weaken frozen content and lineage semantics to simplify implementation.

#### Additional scope dispositions

| Concern | Disposition |
|---|---|
| Project archiving | Deferred as a separate V1 capability; the historical status field is not sufficient justification for carrying forward an undefined project lifecycle. Conversation archiving is included. |
| Message storage model | Revisit in Section 7 and the backend SDD; immutable historical content, exact inheritance and independent branches are normative, not a specific relational scheme. |
| Message content limits | Original 1 MiB UTF-8 limit for user/final assistant content is a candidate for detailed contract review, not fixed by this functional baseline. |
| Message-level permanent deletion | Not a V1 capability; conversation subtree deletion and individual managed-memory deletion are also excluded by D01-25. |
| Semantic conversation search | Excluded by D01-20; ordinary conversation discovery and full history retrieval are included. |
| Automatic conversation titles | Deferred as an inference feature; simple defaults and user modification suffice. Exact defaults and constraints remain contract design decisions. |
| Attachments and multimodal content | Outside the text-based V1 scope (D01-20); historical database attachment references do not authorize implementation. |
| Branch merging | Not a V1 capability; independent branch histories. |
| Client-side active conversation selection | Delegate client selection UX/state to future client SDDs, not a globally mutable backend selection shared among clients. |

#### Deferred design decisions and downstream dependencies

| Concern | Assigned design boundary |
|---|---|
| Provider/model choice and authorization on new or regenerated inference | Section 2.3; Sections 6, 8–9 and backend SDD. |
| Project instruction precedence, current versus captured context, branch-aware history selection and model context budgeting | Section 2.4. |
| Memory eligibility, provenance and exact behavior of a newly completed branch turn with inherited input, ingestion ordering and provider capability verification | Sections 2.5–2.6 and 2.8; backend SDD. |
| Run lifecycle, one nonterminal run constraint, archive-vs-run races, accepted operation recovery/idempotence, durable finalization/checkpoints and explicit cancellation | Section 2.6; Sections 7, 11 and backend SDD. |
| Discovery, active/default selection, history export and paging behavior, exact input/output metadata, supported edits and versions | Sections 2.7, 6–7; backend SDD and future client SDDs where applicable. |
| Archiving, concurrent reassignment and recovery of the canonical archive | Sections 2.6, 2.8; Sections 7–8 and 11; backend SDD. Subtree deletion fences and purge workflows are deferred by D01-25. |
| Message/revision/branch storage layout, exact anchor eligibility and constraints, inherited ordinals, lineage validation, metadata and concurrency representation, transaction and locking strategies | Section 7 and backend SDD; historical schemas and task implementation are reconciliation inputs only. |
| Owner-scope enforcement and error concealment, validation and exact API contracts, operation fingerprints and compatibility | Sections 6–8 and backend SDD. |

Section 2.2 is complete at the functional-requirement level. Begin Section 2.3 with SYS-FR-030. No unresolved downstream design details are approved by omission; implementation and verification remain pending.

### 2.3 Model inference

**Status:** Owner-approved, 2026-12-17. The owner approved SYS-FR-030–SYS-FR-042 and SYS-FR-044–SYS-FR-047, requested clarification of SYS-FR-043, and subsequently approved the revised SYS-FR-043 — Remote inference data boundaries without further considerations. All eighteen requirements are approved; concrete integration feasibility and downstream design remain pending.

The following requirements reconcile the original Mimir inference design, including the historical decision ledger, backend architecture, T13 inference contract, T15 Ollama adapter, T16 execution design, model registry and managed-memory integration, with D01-10, D01-12–D01-14, D01-17–D01-18, D01-20 and D01-23. The original Ollama-only V1 restriction is superseded. Local and remote generation are first-class capabilities; the original implementation and provider-specific contracts are review inputs, not authority to implement unchanged.

#### SYS-FR-030 — Provider-neutral model inference

- **Requirement:** Mimir MUST expose a consistent, provider-neutral model inference capability that supports the integration and replacement of compatible local and remote inference providers without requiring fundamental changes to the conversation archive, working-context management, managed-memory subsystem or public client contracts.
- **Applicability:** All supported conversational and standalone inference integrations.
- **Rationale:** Enable composable, independently replaceable provider integrations while maintaining canonical application behavior (D01-12, D01-14, D01-23).
- **Allocation:** Backend inference architecture; external integration and technology boundaries in Sections 5–6 and 9 and the backend SDD.
- **Verification:** Demonstrate different supported local and remote providers executing through the common inference boundary without changing canonical application behavior or exposing provider-native objects in public application contracts.

#### SYS-FR-031 — First-class local inference

- **Requirement:** Mimir MUST support local model inference as a fully operational V1 capability, independently of remote provider availability, credentials or subscriptions.
- **Applicability:** Supported local inference configurations.
- **Rationale:** Provide a genuine self-hosted execution path, not merely a testing substitute or fallback (D01-10, D01-14).
- **Allocation:** Local inference integration and Section 9 — Technology architecture.
- **Verification:** Execute approved conversational and standalone generation, streaming, cancellation and conversation/context integration through a supported local model on suitable hardware with no remote credentials configured.

#### SYS-FR-032 — Fully local operating mode

- **Requirement:** Mimir MUST support an operating mode in which all model operations necessary for the approved core application capabilities execute locally, without transmitting user content to remote inference providers.
- **Applicability:** All approved inference and memory workloads when local-only operation is selected.
- **Rationale:** Preserve local-first operation and user control of workload placement independently of remote connections (D01-10, D01-13–D01-14, D01-17).
- **Allocation:** Inference configuration, managed-memory integration and Section 8 — Security and trust architecture; operational verification in Sections 10–11 and backend SDD.
- **Verification:** Exercise conversational and standalone inference, memory ingestion, consolidation and retrieval with remote model services inaccessible and no remote credentials required. Verify local-only user and deployment restrictions across interactive and background model workloads.

#### SYS-FR-033 — First-class remote inference

- **Requirement:** Mimir MUST support conversational and standalone inference through approved external model providers while retaining the same authoritative conversation, context and managed-memory capabilities available through local inference.
- **Applicability:** Supported remote inference connections.
- **Rationale:** Make remote execution practical on hardware not suited to sustained local generative model execution while preserving canonical local data and continuity (D01-10, D01-12, D01-14).
- **Allocation:** Backend remote inference integration; Sections 5–6, 8–9 and backend SDD.
- **Verification:** Execute conversational and standalone inference through an authorized remote connection; verify canonical persistence for conversations and compatible context/memory integration without a separate archive.

#### SYS-FR-034 — Subscription-backed remote inference

- **Requirement:** Mimir MUST evaluate and, subject to successful feasibility verification, support an officially authorized subscription-backed remote inference connection through which eligible users can utilize their own provider subscription entitlements.
- **Applicability:** Eligible subscription-backed provider connections.
- **Rationale:** Prefer the owner's existing OpenAI subscription for personal remote inference where an officially supported integration can satisfy the application requirements (D01-10, D01-12–D01-13).
- **Allocation:** Remote inference integration, provider authorization and Section 9 — Technology architecture; feasibility and trust review in Sections 6 and 8.
- **Verification:** Demonstrate eligible inference using an officially authorized user subscription entitlement without a separately billed API credential; verify the required feasibility criteria below or return the unresolved integration decision for owner review.

#### SYS-FR-035 — Usage-based remote inference

- **Requirement:** Mimir MUST support at least one remote inference connection through which an authenticated user can utilize their own separately billed provider credentials, independently of subscription-backed inference availability.
- **Applicability:** User-authorized, usage-based remote connections.
- **Rationale:** Permit explicit paid remote execution when a subscription is unavailable, exhausted or not preferred, without sharing another user's entitlement (D01-12–D01-14).
- **Allocation:** Remote inference integration and provider connection management; technology selection in Section 9.
- **Verification:** Execute inference using a user's separately billed connection while that user's subscription connection is unavailable or unconfigured; confirm no implicit connection substitution.

#### SYS-FR-036 — User-owned provider connection management

- **Requirement:** Mimir MUST allow authenticated users to configure, authorize, inspect, disable and remove their own remote inference-provider connections. Provider connection management MUST remain independent of Mimir account authentication and canonical user identity.
- **Applicability:** All user-owned remote provider connections.
- **Rationale:** Support independent personal authorization, multiple connections and different billing routes regardless of application session or account identity (D01-13, SYS-FR-002, SYS-FR-013).
- **Allocation:** Provider connection management and Section 8 — Security and trust architecture; client-facing operations in Sections 2.7 and 6 and backend SDD.
- **Verification:** Configure multiple connections, inspect nonsecret status, renew or replace authorization, disable and remove connections; verify that the Mimir identity and existing application data remain unchanged and that removed or disabled connections cannot authorize new work.

#### SYS-FR-037 — Provider credential and entitlement isolation

- **Requirement:** Mimir MUST ensure that every remote inference operation utilizes credentials and provider entitlements authorized for the owning Mimir user. Mimir MUST NOT substitute another user's credentials, subscription, billing account or remote provider connection.
- **Applicability:** All remote provider operations, including background memory processing.
- **Rationale:** Maintain the multi-user ownership and bring-your-own-credential boundary for both foreground and asynchronous calls (D01-11–D01-13, SYS-FR-001, SYS-FR-013).
- **Allocation:** Provider authorization, execution management and Section 8; managed-memory integration in Section 2.5 and backend SDD.
- **Verification:** Configure distinct remote connections for multiple users, including background memory work; verify that every invocation uses the correct owner-authorized connection and that unauthorized credential access or substitution is denied.

#### SYS-FR-038 — Model discovery and capability inspection

- **Requirement:** Mimir MUST allow an authenticated user to discover the models available through enabled and authorized inference-provider connections and inspect the relevant capabilities and limitations of those models.
- **Applicability:** Enabled local and user-authorized remote connections.
- **Rationale:** Allow informed model and billing-route selection across providers that differ in capabilities, entitlement and availability (D01-12–D01-14, D01-16).
- **Allocation:** Backend model registry and inference-provider integrations; exact discovery and public representations in Sections 6, 8–9 and backend SDD.
- **Verification:** Discover models via distinct authorized connections; verify correct model/profile identity, route and capability representation and exclusion of disabled or unauthorized models from selectable options.

#### SYS-FR-039 — Explicit model selection and personal defaults

- **Requirement:** Mimir MUST allow an authenticated user to select an authorized model for an inference operation and establish a personal default inference configuration for subsequent operations.
- **Applicability:** All conversational and standalone inference submissions.
- **Rationale:** Support predictable personal choices and per-invocation overrides without conflating model identity with provider authorization or billing (D01-12–D01-14, SYS-FR-005).
- **Allocation:** Model selection, user preferences and Section 2.7 — Client interaction; exact contract and run acceptance semantics in Sections 2.6, 6 and backend SDD.
- **Verification:** Exercise explicit selection, personal defaults and a permitted deployment-local default when no personal preference exists; reject invalid or unavailable selected configurations without substituting another connection.

#### SYS-FR-040 — Model capability and configuration validation

- **Requirement:** Mimir MUST validate an inference operation against the supported capabilities and configuration of its selected model and provider connection. Unsupported required capabilities or incompatible configuration MUST NOT be silently ignored or misrepresented as supported.
- **Applicability:** All model configurations and inference requests.
- **Rationale:** Support heterogeneous providers without pretending their controls, capacities or semantics are identical (D01-14, D01-23).
- **Allocation:** Model registry, inference integrations and Section 2.4 — Context management; technology evidence in Section 9 and contracts in backend SDD.
- **Verification:** Submit supported and unsupported configurations to different models; verify correct validation, explicit rejection or reporting of limitations without silently claiming unsupported controls were applied.

#### SYS-FR-041 — Explicit provider switching and fallback

- **Requirement:** Mimir MUST allow authenticated users to explicitly switch between supported and authorized inference models and provider connections while retaining access to their existing conversation and relevant managed memory. Mimir MUST NOT automatically switch to another provider or billing arrangement following an inference failure, quota exhaustion or provider unavailability.
- **Applicability:** Model changes, provider failures and exhausted usage allowances.
- **Rationale:** Preserve conversation continuity, cost control and predictable external data boundaries without hidden routing (D01-12–D01-14, D01-20).
- **Allocation:** Inference selection and Section 2.6 — Execution management; retry/fallback behavior and connection identity in backend SDD.
- **Verification:** Simulate provider failure, quota exhaustion and revoked authorization; verify explicit failure reporting, no automatic alternative invocation and continuation with existing context following a new authorized user selection.

#### SYS-FR-042 — Independent model workload configuration

- **Requirement:** Mimir MUST support independent model configurations for conversational generation, managed-memory generation and embedding generation. Selecting or changing the conversational model MUST NOT implicitly change the models, provider connections or billing arrangements used for memory processing or embedding generation.
- **Applicability:** All generative and embedding workloads.
- **Rationale:** Maintain independent workload placement and billing decisions, and enable practical remote generative operation on limited local hardware while retaining the fully local path (D01-10, D01-14, D01-17, D01-23). The owner approved the extension to separately authorized remote memory generation subject to Mem0 feasibility.
- **Allocation:** Inference configuration and Section 2.5 — Long-term memory; Sections 7–9 and backend SDD for embedding compatibility and provider isolation.
- **Verification:** Configure independent workload models/connections; change conversational selection and verify no implicit memory-generation or embedding configuration change. Verify all-local operation and separately selected remote memory-generation operation when its required feasibility is established.

#### SYS-FR-043 — Remote inference data boundaries

- **Requirement:** Mimir MUST transmit only the owning user's information and applicable application instructions required for inference through the selected remote provider connection. Mimir MUST retain authoritative ownership and management of its conversation archive and managed-memory lifecycle independently of external inference providers.
- **Applicability:** All remote model workloads.
- **Rationale:** Preserve user isolation, local-first data ownership and independence from external inference providers without introducing redundant data-transfer authorization mechanisms.
- **Allocation:** Context management, inference integration, managed-memory integration and security architecture.
- **Verification:** Verify that remote inference receives the applicable owner-scoped working context, that no cross-user data is disclosed, and that external inference providers do not become authoritative dependencies for retrieving canonical conversation history or managed memory.

#### SYS-FR-044 — Streaming model generation

- **Requirement:** Mimir MUST support incremental streaming of model-generated conversational and standalone responses through a normalized, provider-independent interface. Successful inference MUST produce one authoritative, completed result.
- **Applicability:** All supported conversational and standalone model generation.
- **Rationale:** Retain streaming-first inference with consistent canonical completion behavior across provider-specific protocols (D01-16, D01-18, SYS-FR-021).
- **Allocation:** Inference integration, execution management and Section 6 — Integration and communication architecture.
- **Verification:** Execute streamed inference through deterministic test providers and supported local and remote integrations; verify ordered incremental output and one authoritative completion outcome distinct from provisional content.

#### SYS-FR-045 — Model generation cancellation

- **Requirement:** Mimir MUST allow an authenticated user to request cancellation of an owned model-generation operation and MUST propagate cancellation to the selected inference provider through its supported mechanisms.
- **Applicability:** Active conversational and standalone generation.
- **Rationale:** Preserve explicit user control and truthful application execution state without assuming a remote provider can guarantee cessation or eliminate incurred usage (D01-16, D01-18).
- **Allocation:** Inference provider integrations and Section 2.6 — Execution management.
- **Verification:** Exercise cancellation before and during execution, including provider limitations and completion races; verify requested versus confirmed state, correct provider propagation where supported, and no false successful response after authoritative cancellation.

#### SYS-FR-046 — Inference failure reporting and retry safety

- **Requirement:** Mimir MUST normalize inference failures into meaningful application-level outcomes and MUST NOT automatically replay an inference operation when doing so could cause duplicate generation, duplicate externally billed usage or contradictory committed results.
- **Applicability:** All inference-provider operations.
- **Rationale:** Ensure predictable failure handling and prevent hidden duplicate execution or charges across local and remote providers (D01-12, D01-16, SYS-FR-027, SYS-FR-041).
- **Allocation:** Inference error normalization and Section 2.6 — Execution management; exact error catalog and retry/reconciliation rules in Sections 6, 11 and backend SDD.
- **Verification:** Inject transient, permanent and ambiguous provider failures; verify meaningful classification, safe bounded retries only under the approved policy, truthful partial/terminal state, and absence of unintended duplicate execution or provider substitution.

#### SYS-FR-047 — Inference provenance and usage reporting

- **Requirement:** Mimir MUST retain sufficient owner-scoped execution metadata to identify the model and provider connection used for an inference operation, its execution outcome and the usage information reported by the provider when available.
- **Applicability:** Conversational, standalone and applicable background model operations.
- **Rationale:** Make local, subscription-backed and usage-based execution traceable without inventing exact usage values or implementing a billing service (D01-12–D01-13, D01-16, D01-20).
- **Allocation:** Inference execution metadata, security and operational observability in Sections 7–8 and 11 and backend SDD.
- **Verification:** Execute requests across different model and connection types; verify correct owner-scoped provenance and truthful available or unknown usage information without exposing secret credentials.

#### Reviewed behavioral policies and design boundaries

These dispositions clarify SYS-FR-030–SYS-FR-047 at the system-behavior level. Logical terms identify responsibilities and decisions, not a required schema, registry class, plugin protocol, or implementation technology.

##### Conceptual inference model

| Concept | Meaning |
|---|---|
| Inference provider | Integration with a local runtime or external model execution service, responsible for normalizing provider-specific authentication, requests, capabilities, events, errors and cancellation behind the approved inference boundary. |
| Provider connection | A configured access route to a provider, incorporating the applicable owner or deployment boundary, authorization and billing/entitlement model. Distinct subscription-backed and separately billed connections to the same provider remain distinct selections. |
| Model profile | A selectable model configuration with identity and validated available capabilities/limitations. Model names alone do not identify an authorized execution route. |
| Model workload | The purpose of model execution: conversational/standalone generation, managed-memory extraction/consolidation, or embedding generation. These configurations remain independent. |

Mimir owns canonical conversation, context and execution behavior. Mem0 remains initially responsible for its encapsulated managed-memory lifecycle under D01-17; the normalized conversational inference boundary and managed-memory boundary need not share a common provider superclass or force the memory provider through the same implementation interface. Provider-native objects and persistent remote conversation facilities are not required public or canonical application contracts.

##### Selection, authorization and execution policies

| Concern | Reviewed policy and requirement relationship |
|---|---|
| Local path | Support local interactive and standalone inference through replaceable runtime integration; local inference remains operational without remote authorization on suitable hardware. An authorized deployment-provisioned local runtime may be shared across users without sharing user data. Ollama remains a candidate (SYS-FR-030–SYS-FR-031). |
| Local-only mode | Enforce local-only operation per user and support a deployment-wide restriction. Local-only covers interactive and background memory/embedding model workloads, not just conversational selection. No remote credentials or external model calls are required. Define policy changes, queued work handling, administrator controls and egress safeguards downstream (SYS-FR-032). |
| Remote path | At least one supported, independently usable usage-based remote integration is required. Subscription-backed inference is preferred and conditional on successful feasibility assessment, not guaranteed by possession of a subscription (SYS-FR-033–SYS-FR-035). |
| Multiple connections | Support multiple owner-authorized remote connections, including distinct routes to one vendor. Users may inspect nonsecret configuration/authorization status, establish, renew/replace, disable and remove their own connections. Neither provider authorization nor its removal changes the Mimir identity. Define in-flight and queued work treatment, revocation, credential retention and operational cleanup downstream (SYS-FR-036–SYS-FR-037). |
| Credential selection | Every model operation against a remote provider MUST use the selected owner's valid authorization. No implicit deployment-wide paid credential, shared subscription, or other user's entitlement. Apply this rule equally to delayed background workloads; revoke or fail affected operations without another user's credential substitution (SYS-FR-037). |
| Model discovery | Provide owner-aware discovery for enabled, authorized connections. Identify provider/model, local/remote location, subscription/usage-based route, availability, supported input, context capacity and applicable generation/streaming/cancellation controls and limitations. Validated configuration may supplement provider catalogs; unknown support must not be represented as verified. Exact freshness and unavailable-state semantics remain downstream (SYS-FR-038–SYS-FR-040). |
| Selection precedence | Explicit request selection takes precedence over the user's configured personal default; a permitted deployment-local default is eligible only when no personal default is configured. If no applicable selection exists, require a valid choice. An explicit or personal selection that is invalid, disabled, unavailable or unauthorized is rejected/reported, not silently replaced by a lower-precedence choice. Persistent project/conversation-level defaults are deferred (SYS-FR-039, SYS-FR-041). |
| Continuing paid use | A user may explicitly select a usage-based connection as a personal default for ordinary inference, without a new confirmation for each invocation. The chosen configuration includes connection and billing route, not merely model identifier. Workload-specific defaults do not implicitly authorize another workload (SYS-FR-035, SYS-FR-039, SYS-FR-042–SYS-FR-043). |
| Capability validation | Support a small common conversational capability set while explicitly representing differences. Unsupported required controls, context constraints or incompatible configuration cannot be silently ignored. No requirement for every provider to implement identical temperature, reasoning, structured-output, token-limit or cancellation controls; Section 2.4 must define safe effective context/input and output limits for each supported route (SYS-FR-040). |
| Explicit switching | Switching models/connections preserves canonical archive and access to relevant memory. A failure, exhausted allowance or lapsed authorization does not authorize an automatic model or provider substitution, including a local/free fallback. Require the user to select an alternative or restore the selected connection. Retrying an ambiguous accepted operation is distinct from explicitly initiating new generation; Section 2.6 defines safe retry rules (SYS-FR-041, SYS-FR-046). |
| Remote data boundary | Explicit selection or configuration of a remote provider for a particular model workload constitutes authorization to transmit the applicable inference context to that provider. No separate data-transfer authorization workflow is required in V1. Possession or configuration of a connection alone does not select it for all workloads. Maintain owning-user isolation, workload placement, selected connection and applicable application instructions. No separate consent screen, per-request confirmation, content-classification framework or outbound-data approval mechanism is required. The canonical archive and durable managed-memory lifecycle remain under Mimir's authority (SYS-FR-001, SYS-FR-032, SYS-FR-037, SYS-FR-041–SYS-FR-043). |
| Streaming and completion | Streaming-first generation for both conversational and standalone inference; a nonstreaming consumer may collect the stream. Normalize output ordering and terminal outcome without treating fragments or interrupted results as successful canonical assistant content. Exact events, completion, recovery and materialization rules remain in Sections 2.6 and 6 (SYS-FR-021, SYS-FR-044). |
| Cancellation | User requests cancellation of owned work; propagate through the provider's available mechanism where applicable. A request is not confirmed cancellation. Authoritative terminal-state races and partial output are governed by execution design. Do not promise confirmed remote cessation or absence of charges solely because Mimir accepts cancellation (SYS-FR-045). |
| Failure and retry | Distinguish configuration, authorization, exhausted entitlement/quota, provider availability, context capacity, interrupted output and ambiguous external outcome. Bounded automatic retry only when the approved execution policy establishes safety; no blind replay of ambiguous or potentially duplicate chargeable work. Exact retry limits and reconciliation are deferred (SYS-FR-046). |
| Provenance and usage | Retain relevant owner-scoped model and connection identities, local/subscription/usage route, applicable configuration version, timing, terminal outcome and provider-reported usage if available. Represent unavailable usage as unknown; do not fabricate exact tokens or costs. No central billing, chargeback or cost guarantee (SYS-FR-047). |

##### Independent workload configuration

| Workload | V1 placement and authorization |
|---|---|
| Conversational and standalone generation | Required local and remote paths. Subscription-backed path preferred, subject to successful feasibility verification; independently billed user-owned path required. |
| Memory extraction and consolidation | Required local capability. Include at least one independently configured and explicitly selected user-authorized remote generative integration, subject to verifying Mem0 compatibility and enforcing per-user authorization. This is an approved extension of the original local-only memory-generation direction (SYS-FR-042). Do not infer that a subscription connection also supports or authorizes background memory-generation calls. |
| Embedding generation | Retain local embeddings as the V1 direction. Remote embeddings are deferred. Preserve a consistent embedding representation and controlled compatibility/migration strategy across memory ingestion and retrieval; do not change embedding configuration when conversational model or billing route changes. Section 2.5 and Sections 7 and 9 establish the exact embedding configuration and migration boundaries. |

Illustrative workload combinations (not provider/model commitments):

| Workload | Fully local | Hybrid | Remote generative workloads |
|---|---|---|---|
| Conversational generation | Local | Subscription-backed or separately billed remote | Subscription-backed or separately billed remote |
| Memory generation | Local | Local | Separately selected and authorized remote generation |
| Embeddings | Local | Local | Local |
| Canonical data | Self-hosted | Self-hosted | Self-hosted |

The configurations preserve the same canonical archive and managed-memory lifecycle. Separately selecting an authorized remote model for memory extraction/consolidation authorizes the applicable remote processing for that workload, not an additional consent step per job. No automatic inference provider fallback or change to the embedding configuration follows conversational provider failure. Detailed scope of configuration, model-profile versions, queued work capture/revalidation and memory-provider execution are downstream decisions.

##### Required feasibility review and technology candidates

Section 9 must review these candidates and record validation evidence before approving specific integrations or versions. No provider capability is assumed proven by this functional baseline.

| Candidate | Required disposition |
|---|---|
| Ollama | Evaluate as initial local model runtime against first-class local inference, fully local managed-memory operation and the provider replacement boundary. |
| OpenAI Sign in with ChatGPT | Preferred officially documented subscription-backed integration. Validate registration and intended self-hosted deployment eligibility, owner-bound authorization/renewal/revocation, account-specific model discovery, streaming/completion, cancellation limitations, supported controls, allowance exhaustion, and compatibility with Mimir-owned context and history. If infeasible, escalate to owner review; do not use unofficial access or silently substitute separately billed usage. |
| OpenAI API | Preferred initial separately billed remote integration candidate. Validate user-owned API credentials, capability and billing-route distinction, streaming and failure handling. |
| Anthropic and other providers | Additional candidate integrations through compatible provider adapters, not mandatory V1 implementations. OpenAI-compatible endpoints may be evaluated; this does not authorize arbitrary user-provided network destinations or unrestricted provider plugins. |
| Mem0 | Selected initial managed-memory provider under D01-17. Validate local and separately authorized remote memory-generation compatibility, owner-specific configuration and credentials in concurrent background execution, local embedding operation, memory lifecycle requirements and safe failure handling. If the required remote generation extension is infeasible, escalate rather than weaken isolation or silently substitute another inference route. |
| Qwen3-Embedding-4B | Original local embedding candidate; validate model configuration, accuracy/adequacy, vector compatibility, runtime and memory-provider requirements. No embedding dimension, version or runtime is finalized by this section. |

**Non-normative feasibility references:** [OpenAI Sign in with ChatGPT overview](https://developers.openai.com/siwc/token-sharing-open-source), [models and inference](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference), [preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations), and [separate API billing](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform), reviewed during Section 2.3 development. The documented integration supports eligible plan-backed inference; preview limitations include streaming and restrictions on certain generation controls. This is documentation evidence, not a Mimir interoperability test or a guarantee of plan coverage, supported background extraction, embedding access, cost or eventual cloud eligibility. Recheck the current provider documentation and validate the selected integration during technology review.

#### Additional scope dispositions

| Concern | V1 disposition |
|---|---|
| Local and remote conversational inference | Both required; no separate archive or distinct memory system for each provider. |
| Subscription-backed inference | Preferred, conditional on successful feasibility review. |
| Usage-based remote inference | At least one owner-authorized provider required; not a requirement to ship every adapter. |
| Remote memory generation | Included subject to explicit per-workload selection and successful Mem0 feasibility. Local memory generation remains mandatory. |
| Local embeddings | Initial V1 direction; remote embeddings deferred. |
| Automatic provider fallback and model routing | Excluded for V1, including automatic local/free fallback. |
| Provider-specific features | Represent explicitly; V1 does not require feature parity beyond approved core capabilities. |
| Separate data-transfer authorization | Not required; explicit workload-specific selection or configuration is sufficient. User isolation and authorized connection boundaries remain mandatory. |
| Central billing and chargeback | Excluded; report provider usage when available without fabricating charges or cost guarantees. |
| Custom inference runtime, agent harness and tool execution | Deferred consistent with D01-20 and D01-23. |

#### Deferred design decisions and downstream dependencies

| Concern | Assigned design boundary |
|---|---|
| Model-compatible context assembly, effective capacities, optional versus mandatory content, token estimates and output reservation | Section 2.4 and backend SDD. |
| Memory-generation and embedding configuration, local/remote Mem0 capability, user-scope enforcement, embedding compatibility and retrieval/ingestion semantics | Section 2.5; Sections 7–9; backend SDD. |
| Provider authorization validity at execution, queued work capture versus current policies, no duplicate billable execution, cancellation races, checkpoint/finalization, retry and recovery | Section 2.6; Sections 7–8 and 11; backend SDD. |
| Model registry discovery, availability and refresh semantics, canonical model/profile/connection metadata, user preferences and client contract | Sections 2.7, 6–7 and backend SDD; future client SDDs for user interaction. |
| Connection removal, credential and execution provenance lifecycle and bounded retention | Section 2.8; Sections 7–8 and 11; backend SDD. |
| Deployment-local defaults, permitted providers, local-only deployment policies, model/runtime configuration and health | Section 2.9; Sections 8–11 and backend SDD. |
| Secret storage, subscription OAuth/credential lifecycle, user ownership, trust boundary enforcement and remote provider endpoints | Section 8 and backend SDD; no separate data-transfer consent workflow for V1. |
| Adapters, exact API transports, provider-specific capabilities and limitations, subscription route and remote memory-generation feasibility | Sections 5–6, 8–9 and backend SDD; explicit owner review on infeasibility. |
| Usage, provenance, observability and resource policies | Sections 3, 7–8 and 11 and backend SDD; no billing platform. |

Section 2.3 is complete at the functional-requirement level. Begin Section 2.4 with SYS-FR-048. No technology selections, feasibility outcomes, exact provider contracts or downstream implementation decisions are approved by omission; implementation and verification remain pending.

### 2.4 Context management

**Status:** Owner-approved, 2026-12-18. All fifteen requirements SYS-FR-048–SYS-FR-062 approved without modification or additional considerations.

The following requirements reconcile the historical backend architecture, T14 working-context assembler, T34 memory retrieval, prompt and memory contract and context acceptance criteria with the finalized Section 1 baseline and approved Sections 2.1–2.3. The historical conflict between optional context allocation and overflow eviction is resolved by the reviewed priority policy below. Historical physical structures and wire formats are not independent implementation authority.

#### SYS-FR-048 — Independent working-context assembly

- **Requirement:** Mimir MUST construct a request-specific working context independently of the selected inference provider and managed-memory implementation. Working-context assembly MUST NOT modify the canonical conversation archive or managed-memory state.
- **Applicability:** All conversational and standalone inference requests.
- **Rationale:** Preserve composable architecture and distinct responsibilities of authoritative archive, managed memory and transient working context (D01-16–D01-18, D01-23, SYS-FR-030).
- **Allocation:** Backend context management; logical boundaries and integration design in Sections 5–7 and the backend SDD.
- **Verification:** Construct equivalent working contexts using different supported inference and memory integrations; verify that assembly does not modify persistent application state.

#### SYS-FR-049 — Authorized context source selection

- **Requirement:** Mimir MUST restrict working-context construction to the current request, applicable application instructions and information accessible within the owning user's authorized resource boundary.
- **Applicability:** All working-context source retrieval and assembly.
- **Rationale:** Reinforce user isolation and selected workload/provider boundaries without a distinct data-transfer consent system (D01-11, D01-13, SYS-FR-001, SYS-FR-037, SYS-FR-043).
- **Allocation:** Context gathering and Section 8 — Security and trust architecture.
- **Verification:** Attempt context assembly using another user's conversation, project or memory information; verify unauthorized content cannot enter model input.

#### SYS-FR-050 — Instruction precedence

- **Requirement:** Mimir MUST distinguish application-level instructions, applicable user-defined project instructions and the current user request, preserving their respective instruction authority during working-context assembly.
- **Applicability:** All assembled requests containing instructions or reference information.
- **Rationale:** Preserve application constraints and explicit user intent while incorporating project-level guidance and avoiding unintended promotion of retrieved information (SYS-FR-015, SYS-FR-043).
- **Allocation:** Context management and inference-provider serialization; trust and enforcement in Section 8 and backend SDD.
- **Verification:** Construct conflicting application, project, current-request and retrieved-memory inputs; verify their intended roles and authority are preserved in the context representation.

#### SYS-FR-051 — Branch-aware conversation history selection

- **Requirement:** Mimir MUST select historical conversational context from the authoritative visible history of the target conversation, preserving chronological order and exact inherited message content.
- **Applicability:** All persistent conversational inference, including nested branches.
- **Rationale:** Respect independent branch history without incorporating excluded parent suffixes or repeating the current input (SYS-FR-020–SYS-FR-025).
- **Allocation:** Conversation management and context gathering; information model in Section 7.
- **Verification:** Construct context for ordinary and nested branches, editing and regeneration; verify selected history belongs to the branch's visible history, retains exact content and order, and represents the current request exactly once.

#### SYS-FR-052 — Managed-memory context retrieval

- **Requirement:** Mimir MUST retrieve relevant managed memories within the authenticated user's ownership boundary for ordinary conversational and standalone inference, subject to the applicable context policy and available memory subsystem capabilities.
- **Applicability:** Conversational and standalone inference.
- **Rationale:** Carry relevant durable knowledge across conversation/project boundaries and avoid a separate application-owned semantic retrieval engine (D01-09, D01-16–D01-18, D01-23).
- **Allocation:** Context gathering and Section 2.5 — Long-term memory.
- **Verification:** Retrieve relevant owned memories across conversations and projects; verify owner isolation, provider relevance ordering and that project affinity does not become a restrictive memory partition.

#### SYS-FR-053 — Standalone inference context

- **Requirement:** Mimir MUST support construction of a working context for standalone inference without requiring a persistent conversation, canonical message history or newly created conversation record.
- **Applicability:** Standalone inference as defined by D01-18.
- **Rationale:** Provide memory-enhanced one-shot inference without implicit conversation creation, history retrieval or ingestion (D01-18, SYS-FR-016, SYS-FR-033).
- **Allocation:** Context management and Section 2.6 — Execution management; client selection in Section 2.7.
- **Verification:** Execute a standalone request without a conversation identifier; verify relevant memory retrieval, no implicit conversational history, project instructions only for explicitly supplied owned project context, and no persistent conversation creation or ingestion.

#### SYS-FR-054 — Context consistency during execution

- **Requirement:** Mimir MUST construct each accepted inference operation's working context from a coherent, identifiable set of applicable conversation state, project instructions, model configuration and retrieved memory information.
- **Applicability:** Accepted conversational and standalone inference operations.
- **Rationale:** Make queued and concurrent execution consistent with accepted operation intent while accounting for eventually consistent managed memory and current authorization (SYS-FR-026–SYS-FR-027, SYS-FR-036–SYS-FR-043).
- **Allocation:** Context management, Section 2.6 — Execution management and Section 7 — Data and information architecture.
- **Verification:** Modify conversation metadata, project instructions or model preferences after request acceptance; verify the operation uses its applicable accepted context configuration, gathers memory under the approved policy, and does not bypass subsequent access restrictions.

#### SYS-FR-055 — Model-aware context budgeting

- **Requirement:** Mimir MUST construct working contexts within the validated effective input and output capacity constraints of the selected model and provider connection.
- **Applicability:** All supported inference configurations.
- **Rationale:** Preserve safe and truthful request construction across heterogeneous model context windows, request formats, tokenization facilities and output controls (SYS-FR-038–SYS-FR-040).
- **Allocation:** Context assembler, model registry and inference integrations; technology capability validation in Section 9 and backend SDD.
- **Verification:** Generate contexts for models with differing capacities and tokenization characteristics; verify that the final serialized request satisfies the validated effective budget, including protocol overhead and required reservations; distinguish exact counting from conservative estimation.

#### SYS-FR-056 — Mandatory context preservation

- **Requirement:** Mimir MUST preserve the complete mandatory input required for an inference request. When mandatory input and required execution reservations exceed the selected model's effective capacity, Mimir MUST reject the operation explicitly rather than silently truncate mandatory content.
- **Applicability:** All context assembly operations.
- **Rationale:** Protect immediate user intent and applicable instructions from hidden truncation, including under model/provider changes (D01-16, SYS-FR-040–SYS-FR-041).
- **Allocation:** Context management; typed error and execution semantics in Sections 2.6 and 6.
- **Verification:** Exercise requests whose mandatory inputs or required reservations exceed the model budget; verify explicit failure, no silent truncation and no automatic model/provider fallback.

#### SYS-FR-057 — Prioritized optional context allocation

- **Requirement:** Mimir MUST allocate the remaining context capacity between recent conversational history, relevant managed memories and older conversational history according to a defined, deterministic selection policy.
- **Applicability:** Contexts containing optional history and memory candidates.
- **Rationale:** Preserve immediate conversational continuity and relevant durable knowledge before older history; reconcile the historical inconsistency between allocation and eviction priorities (D01-09, D01-16–D01-17).
- **Allocation:** Working-context assembler; exact configuration, selection and accounting algorithm in backend SDD.
- **Verification:** Exercise small and large model budgets with varying history and memory availability; verify selection priorities, redistribution of unused capacity, deterministic reverse-priority eviction and mandatory content preservation.

#### SYS-FR-058 — Coherent context units and duplicate suppression

- **Requirement:** Mimir MUST preserve the logical integrity of selected conversation and memory information during context budgeting and MUST prevent unintended duplication of context elements.
- **Applicability:** Optional context selection and final budget reconciliation.
- **Rationale:** Preserve original message/turn meaning and memory content without corrupting chronology or erasing intentional repeated events (SYS-FR-020–SYS-FR-021, SYS-FR-051).
- **Allocation:** Context management; logical units, source identities, and duplicate equivalence criteria in backend SDD.
- **Verification:** Exercise oversized memory records, incomplete historical turns, repeated legitimate messages and duplicate retrieval results; verify coherent selection without silent modification of source content or fabricated responses.

#### SYS-FR-059 — Deterministic context assembly

- **Requirement:** Mimir MUST produce equivalent working-context selection, ordering and assembly diagnostics when supplied with identical context candidates, model configuration and context policy.
- **Applicability:** Working-context assembly and capacity reconciliation.
- **Rationale:** Enable independently testable, reproducible selection without dependent model calls or hidden mutations; retrieval results may evolve between invocations (SYS-FR-048, SYS-FR-057).
- **Allocation:** Backend context management; deterministic candidate identity/order and counting seams in backend SDD.
- **Verification:** Repeat assembly with identical supplied inputs, model configuration, policy and applicable counting inputs; verify equivalent selected content, ordering and diagnostics without external calls or persistent state changes during selection and assembly.

#### SYS-FR-060 — Context source and instruction integrity

- **Requirement:** Mimir MUST preserve distinctions between application instructions, user instructions, historical conversation content and retrieved memory information when representing working context for an inference provider. Retrieved or historical content MUST NOT acquire privileged instruction authority merely through its inclusion in the context.
- **Applicability:** Context assembly and provider-specific request serialization.
- **Rationale:** Prevent accidental elevation of untrusted historical or retrieved text into application instructions while preserving genuine user intent (SYS-FR-049–SYS-FR-050).
- **Allocation:** Context management, inference integration and Section 8 — Security and trust architecture.
- **Verification:** Assemble historical messages and memory records containing instruction-like text or delimiter characters; verify that source identities, roles and intended authority are preserved during serialization.

#### SYS-FR-061 — Context degradation and unavailable information

- **Requirement:** Mimir MUST distinguish between unavailable optional context sources, unavailable mandatory context sources and context ownership or integrity failures. Inference MAY proceed with an explicitly degraded context when optional managed memory is unavailable, but MUST NOT proceed when mandatory context or its ownership cannot be established.
- **Applicability:** All context acquisition and assembly failures.
- **Rationale:** Maintain assistant availability during optional memory outages without misrepresenting missing required context or risking cross-user disclosure (D01-16–D01-17, SYS-FR-001, SYS-FR-040, SYS-FR-049).
- **Allocation:** Context management, managed-memory integration and Section 2.6 — Execution management.
- **Verification:** Inject optional memory outages, empty retrieval, budget omissions, mandatory source failures and ownership violations; verify distinct normal, degraded or failed outcomes and fail-closed behavior for ownership/integrity uncertainty.

#### SYS-FR-062 — Context provenance and diagnostics

- **Requirement:** Mimir MUST retain sufficient owner-scoped diagnostic information to identify the context policy, selected context sources, applicable model configuration, context-budget estimates and any relevant omissions or degradation associated with an inference operation.
- **Applicability:** Accepted inference operations and context construction diagnostics.
- **Rationale:** Support architectural verification and troubleshooting without introducing additional raw assembled-prompt retention or credential exposure (SYS-FR-047, SYS-FR-059).
- **Allocation:** Context management, execution metadata and operational observability; Sections 7–8 and 11 and backend SDD.
- **Verification:** Inspect diagnostic evidence for successful, degraded and failed context assembly; verify meaningful owner-scoped provenance, counting method and omission information without raw assembled-prompt or credential disclosure.

#### Reviewed behavioral policies and design boundaries

These policies clarify the approved functional requirements. They identify logical responsibilities and observable behavior, not prescribed class signatures, exact prompt schemas, tokenization libraries, numerical limits, persistence mechanisms or provider-specific details.

##### Information domains and logical context flow

| Domain | Responsibility |
|---|---|
| Canonical conversation archive | Authoritative persistent conversation history and immutable inherited content; backend-owned. |
| Managed memory | Durable user-scoped information extracted, consolidated, maintained and retrieved by the replaceable managed-memory provider; Mem0 initially. |
| Working context | Transient request-specific model input assembled by Mimir from applicable instructions, current request, selected visible history and relevant authorized memories; not another authoritative information store. |

Context gathering acquires the applicable authorized sources through existing application/managed-memory boundaries. Context assembly selects, orders, budgets and represents the supplied inputs deterministically and without persistent mutations or external calls. Provider integration serializes the resulting logical working context into compatible requests. The assembler MUST NOT perform memory extraction/consolidation, archive persistence, direct vector-store search or model inference. No shared physical interface between the inference and managed-memory providers is implied (D01-23, SYS-FR-048, SYS-FR-059).

##### Instruction authority and context source integrity

| Priority | Source | Reviewed behavior |
|---|---|---|
| Highest | Application instructions | Application-defined constraints and behavior; user-defined content cannot override enforced system or security boundaries. |
| Immediate intent | Current user request | Explicit immediate task; may intentionally override a conflicting project-level user preference for this request. |
| Persistent guidance | Applicable project instructions | User-defined standing guidance applicable to the associated or explicitly supplied owned project; mandatory inclusion when applicable, subordinate to application constraints and current explicit user intent. |
| Reference | Historical conversation and retrieved managed memories | Relevant prior information and context, not newly privileged application instructions. Earlier user guidance can inform a continuing task without being automatically elevated above the current request. |

Maintain source distinctions and intended roles during normalized assembly and provider-specific serialization. Retrieved or historical instruction-like text cannot become privileged merely through formatting, role conversion or delimiter interpretations. This is an architectural integrity requirement, not a guarantee of perfect model obedience. Actual data and operation authorization MUST be enforced outside the generation model. The precise normalized roles, provider mapping and treatment of incompatible provider request formats belong in Sections 6, 8–9 and the backend SDD (SYS-FR-049–SYS-FR-050, SYS-FR-060).

##### Context acquisition, ownership and consistency

| Concern | Reviewed policy and requirement relationship |
|---|---|
| Owner scope | All gathered information is within the authenticated owning user's resource boundary, with applicable application instructions. Selecting a remote connection for the workload authorizes the applicable transfer; no separate transfer-consent workflow (SYS-FR-001, SYS-FR-037, SYS-FR-043, SYS-FR-049). |
| Branch history | Use the target conversation's exact visible history and inherited prefix in chronological order. Excluded parent suffixes, sibling histories and future ancestor messages are not conversation context merely by lineage. Relevant independently retrieved owned memories may originate from other branches or projects. Represent the current user input exactly once, including edit and regeneration operations (SYS-FR-020, SYS-FR-023–SYS-FR-025, SYS-FR-051). |
| Managed-memory retrieval | Ordinary conversational and standalone inference retrieves relevant user-scoped memory subject to approved policy and capacity. Use the current request as the primary retrieval query; bounded relevant recent context may assist ambiguous follow-ups. Preserve provider relevance order and use project affinity as a soft relevance signal, not a mandatory partition or owner substitute. Do not implement a separate semantic retrieval engine, custom semantic reranker or LLM query-expansion pipeline. Exact query, limits, score semantics and project-affinity feasibility are reviewed in Section 2.5 (SYS-FR-052). |
| Standalone | No conversation identity or canonical message history required. Include application instructions and current input, relevant owned memory, and project instructions/hint only when an owned project context is explicitly supplied. Do not infer history from a recent or sticky conversation. Do not create a persistent conversation or ingest a standalone turn. Client-side project selection and request resolution may create a normal persistent conversation as separately designed in Section 2.7 (D01-18, SYS-FR-053). |
| Accepted context consistency | Bind accepted inference to applicable coherent conversation state, model/connection configuration and project instructions; subsequent ordinary edits/preferences do not silently substitute newer versions for accepted work. Retrieve memory during context gathering, recognizing its eventual consistency. Revalidate applicable ownership, account status, local-only policy and provider authorization before execution. No automatic new generation to reconstruct lost context. Define identity/snapshot representation, concurrent acceptance, queued work, revocation and safe retry rules in Sections 2.6–2.8 and 7–8 (SYS-FR-054). |

##### Mandatory input, budgeting and optional allocation

Determine effective context capacity for the actual selected model/connection. Account for mandatory input, required formatting and protocol overhead, applicable output reservation, estimation safety margin, selected conversation history and selected memories. Prefer a compatible counting facility; otherwise use validated conservative estimation. Reconcile with the final provider-compatible representation, including serialization overhead. Distinguish estimated from exact counts; do not claim a provider-side output control is enforceable when unsupported. Exact capacity limits and reservations must be validated per supported model route, including routes with limited generation controls (SYS-FR-040, SYS-FR-055).

| Classification | Elements |
|---|---|
| Mandatory content | Applicable application instructions, complete applicable project instructions, and complete current user request. |
| Required reservations | Applicable format/protocol overhead, applicable output capacity reservation, and safety margin required by the validated counting policy. |
| Optional content | Coherent recent and older conversation-history units, and relevant managed-memory records. |

If mandatory content and required reservations exceed effective capacity, reject explicitly using the approved context-budget error semantics; do not truncate mandatory content, silently change the model or invoke another provider (SYS-FR-056, SYS-FR-041).

The reviewed optional allocation order is:

1. Allocate recent coherent conversation turns, newest first, up to a configurable soft target.
2. Allocate relevant provider-ranked managed memories within configured retrieval and inclusion limits.
3. Allocate additional older conversation history using remaining capacity.

Redistribute unused capacity dynamically rather than fixing percentages for each source. If final provider-compatible capacity reconciliation detects overflow, remove lower-priority older optional history first, then least-relevant selected memories, then reduce the recent-history soft allocation if necessary; mandatory input and reservations remain protected. This explicitly supersedes the conflicting historical rule that discarded memories before older optional history. Selected history remains chronologically ordered after selection. The exact tier boundaries, deterministic tie-breaking, soft targets, caps, treatment of oversized optional units, counting policy and diagnostics are backend SDD decisions; illustrative token budgets used during owner review are not approved numerical defaults (SYS-FR-057).

Select and evict coherent units without modifying source content: keep an earlier user/completed-assistant turn together rather than splitting it solely to fit the budget; omit an oversized optional memory intact. Preserve logical chronology; do not claim a partial/failed assistant response is completed or fabricate missing responses. Suppress unintended duplicate source/retrieval results, including duplicate memory results, without removing intentional repeated historical user messages solely due to text equality. Do not introduce a separate semantic deduplication, consolidation or summary engine. Define eligible incomplete turns and exact identity/equivalence rules in the backend SDD (SYS-FR-058).

Identical candidate inputs, applicable counting inputs, model configuration and context policy MUST yield equivalent selection, order and assembly diagnostics. This guarantee applies to deterministic assembly, not to the evolving contents or results of independent managed-memory retrieval or model generation. No LLM invocation is required to decide which context candidates to retain (SYS-FR-059).

##### Context availability and degraded operation

| Condition | Reviewed behavior |
|---|---|
| Successful memory retrieval with no relevant results | Proceed normally; empty retrieval is not a failure. |
| Optional history or memory excluded by budget | Follow deterministic omission policy; record relevant omission reasons. |
| Optional memory provider unavailable | Inference MAY continue with explicit memory-degraded status, subject to ownership/integrity checks and downstream timeout/failure policy. |
| Applicable mandatory project or application instructions unavailable | Fail rather than silently omit. |
| Required canonical archive unavailable for conversational inference | Fail; no silent substitution of memory for archive history. |
| Effective model capacity cannot be established safely | Fail explicit configuration/context validation. |
| Source ownership or isolation cannot be established, or context integrity cannot be established | Fail closed; do not allow ambiguous or unauthorized source content into inference. |

The explicit degraded outcome differentiates a genuine outage from empty retrieval and ordinary budget omission. Actual timeouts, error classes, operation outcomes and the client-visible representation are downstream decisions (SYS-FR-061).

##### Context provenance and diagnostics

Retain owner-scoped model configuration identity; applicable project and instruction configuration identity; selected historical-message and available memory identifiers; context policy identity/version; effective context budget, counting/estimation method and estimates; relevant omission reasons; and memory-degradation status. This supports verification and troubleshooting without claiming exact provider counts or exact historical memory provenance beyond supported provider capabilities.

Do not retain an additional full serialized or raw assembled prompt for diagnostic purposes in V1. Do not expose provider credentials, raw prompt/context contents or other users' information in ordinary diagnostic logs, error responses or telemetry. This does not prohibit separately approved retention in the canonical archive or protected execution state required for standalone recovery and other approved lifecycles. Exact diagnostic schema, access, scope, retention and redaction mechanisms remain downstream (SYS-FR-047, SYS-FR-062).

#### Additional scope dispositions

| Concern | V1 disposition |
|---|---|
| Logical assembly, model-specific budgeting, deterministic selection, dynamic allocation and branch-aware history | Required; provider-native serialization and exact algorithms are downstream design. |
| User-scoped memory retrieval and project instructions | Required; project relevance is soft and source trust boundaries apply. |
| Explicit memory degradation and context provenance | Required. |
| Conversation summarization and separate semantic history search | Deferred, consistent with D01-20. |
| Custom semantic memory reranking or LLM-based retrieval-query expansion | Deferred; managed-memory provider retains its retrieval and consolidation responsibilities. |
| Additional full-prompt diagnostic retention | Excluded; replaces the original optional disabled-by-default diagnostic retention proposal. |
| Agentic tool or external knowledge retrieval | Deferred, consistent with D01-20. |

#### Deferred design decisions and downstream dependencies

| Concern | Assigned design boundary |
|---|---|
| Memory retrieval query, bounded follow-up grounding, provider-returned relevance, project affinity, memory identity/provenance and result limitations, memory-provider timeout and stale or provider-consolidated records | Section 2.5; Sections 7–9 and backend SDD. |
| Accepted context binding, queued state and revalidation, atomic acceptance, cancellation, safe replay/retry and terminal execution outcomes | Section 2.6; Sections 7–8 and backend SDD. |
| Standalone/project/conversation request selection and client-visible degraded/failed/normal states | Section 2.7; Section 6 and future client SDDs. |
| Context and operational metadata retention, expiration/cleanup, and restoring prior snapshots | Section 2.8; Sections 7–8 and 11 and backend SDD. |
| Normalized context representations, provider role/serialization mappings, effective context capacities and supported output controls, exact tokenization or conservative estimation | Sections 6, 8–9 and backend SDD. |
| Coherent history units, candidate ordering/tie-breaking, recent-history soft targets, memory caps, oversized unit policy, exact duplicate equivalence and deterministic reconciliation | Backend SDD; information constraints in Section 7 and measurable verification in Sections 3 and 13. |
| Ownership checks, instruction trust boundaries, context access, diagnostic redaction and provider authorization | Section 8 and backend SDD. |
| Model/resource configuration, observability and feasibility of selected provider capabilities | Sections 3, 9–11 and backend SDD. |

Section 2.4 is complete at the functional-requirement level. Exact context algorithms, numerical policy defaults, operational state and compatibility mechanisms remain subject to downstream design approval; implementation and verification remain pending.

### 2.5 Long-term memory

**Status:** Owner-approved, 2026-12-21. The owner approved SYS-FR-063–SYS-FR-076 and SYS-FR-080–SYS-FR-081. SYS-FR-077–SYS-FR-079 were raised for discussion and are deferred by the subsequent owner approval of D01-25. Sixteen active V1 requirements remain in this section; three identifiers are reserved as deferred.

The following requirements reconcile the original Mimir managed-memory design, including the approved historical simplification to fully encapsulated Mem0-backed memory, committed-turn ingestion and semantic retrieval, with D01-09, D01-10, D01-13–D01-14, D01-17, D01-21, D01-23 and D01-25 and Sections 2.1–2.4. Historical memory deletion, account purge and related restoration/fence mechanisms are superseded by D01-25. Historical provider-specific implementation mechanisms are review inputs, not independently authorized designs.

#### SYS-FR-063 — Provider-neutral memory integration

- **Requirement:** Mimir MUST expose a provider-neutral managed-memory capability that supports the integration and replacement of compatible memory providers without requiring fundamental changes to the canonical conversation archive, inference architecture, working-context management or public client contracts.
- **Applicability:** Ingestion, retrieval, owner-scoped browsing and supported maintenance enumeration/export of managed memories; initially Mem0.
- **Rationale:** Make durable memory the defining assistant capability while retaining the composability approved in D01-17 and D01-23.
- **Allocation:** Managed-memory integration boundary; provider adapters and capability contracts in Sections 5–6, 9 and the backend SDD.
- **Verification:** Exercise equivalent supported operations through the provider-neutral boundary and a substitute test provider; demonstrate that provider-specific request and representation details do not leak into canonical conversation, context or client contracts. Validate the selected production provider against the reviewed capability baseline.

#### SYS-FR-064 — Provider-managed extraction and consolidation

- **Requirement:** Mimir MUST delegate memory extraction, consolidation, correction, indexing and maintenance of canonical managed-memory records to the selected memory provider. Mimir MUST NOT implement a parallel custom semantic memory engine.
- **Applicability:** Processing eligible conversational turns and maintaining provider-owned memory.
- **Rationale:** Preserve one authoritative managed-memory lifecycle and avoid reproducing the provider's semantic behavior in the application (D01-17, D01-23, D01-25). Provider-managed consolidation may change or remove existing records; non-destructive V1 scope does not make the provider's memory records immutable.
- **Allocation:** Managed-memory provider; the backend coordinates authorized ingestion and retrieval without owning extraction, deduplication or consolidation algorithms.
- **Verification:** Demonstrate extraction and consolidation of representative repeated facts and corrected preferences using the selected provider; verify no independent application-owned extraction, consolidation or semantic index is required.

#### SYS-FR-065 — Durable managed-memory persistence

- **Requirement:** Mimir MUST support durable, self-hosted persistence of managed memories independently of conversational model execution, active application sessions and ordinary service restarts.
- **Applicability:** Persistent managed-memory state and associated provider-owned storage.
- **Rationale:** Retain personalized knowledge across sessions, model switches and deployment restarts (D01-09–D01-10, D01-17).
- **Allocation:** Managed-memory provider and deployment persistence; Sections 7, 9–11 and backend SDD.
- **Verification:** Ingest representative information, restart application and required provider dependencies, authenticate again and change the conversational inference configuration; verify authorized current memory remains retrievable without replaying the archive.

#### SYS-FR-066 — Managed-memory ownership and isolation

- **Requirement:** Mimir MUST enforce user-scoped ownership for all managed-memory ingestion, retrieval, browsing and supported maintenance operations. Managed-memory operations MUST NOT expose or modify another user's information without authorization.
- **Applicability:** Provider requests, records, queries, maintenance access and memory-processing obligations, including concurrent users.
- **Rationale:** Preserve foundational user isolation across the encapsulated provider boundary (D01-11, D01-13, SYS-FR-001–SYS-FR-002).
- **Allocation:** Application authorization, managed-memory integration and provider isolation mechanisms; Sections 7–8 and backend SDD.
- **Verification:** Use multiple users with overlapping content, identifiers and concurrent processing; verify only the authenticated owner's records are accessible or affected. Exercise missing, inconsistent and malicious ownership inputs, maintenance access and dependency failure.

#### SYS-FR-067 — Eligible committed-turn ingestion

- **Requirement:** Mimir MUST submit only eligible, successfully completed and durably committed conversational turns to the managed-memory ingestion process. Mimir MUST NOT create new ingestion obligations from standalone inference, provisional output, unsuccessful generation or inherited conversation history alone.
- **Applicability:** Newly completed canonical conversational turns, including successful responses on branches and regenerated responses.
- **Rationale:** Derive memory from authoritative completed interactions without treating provisional execution artifacts or inherited history as new facts (D01-17–D01-18, SYS-FR-021, SYS-FR-023–SYS-FR-025, SYS-FR-029).
- **Allocation:** Conversation finalization, execution coordination and memory ingestion eligibility; Sections 2.6, 7 and backend SDD.
- **Verification:** Exercise ordinary success, failed/cancelled generation, standalone inference, inherited-only branching, historical edit and regeneration followed by new successful completion, archiving and project reassignment. Verify eligibility attaches to the exact committed user/assistant turn, not to inherited prefixes or organizational changes. A provider may legitimately make no memory change.

#### SYS-FR-068 — Durable asynchronous memory ingestion

- **Requirement:** Mimir MUST establish a durable memory-ingestion obligation when an eligible conversational turn is successfully committed and MUST process that obligation asynchronously, independently of the completion of the conversational inference request.
- **Applicability:** Successful eligible turn finalization, durable handoff and subsequent background processing.
- **Rationale:** Preserve eligible work across interruptions without putting semantic extraction and consolidation on the response critical path (D01-17, SYS-FR-021).
- **Allocation:** Transactional conversation finalization and durable ingestion coordination; Sections 2.6, 7, 9–11 and backend SDD.
- **Verification:** Interrupt execution before and after durable finalization and before ingestion processing; verify no lost eligible obligation, no obligation for an uncommitted turn and conversational completion independent of memory-provider response time or availability. Finalization and obligation establishment must be atomic; a transactional outbox is a candidate, not a requirement for separate broker infrastructure.

#### SYS-FR-069 — Ordered memory mutation processing

- **Requirement:** Mimir MUST preserve consistent ordering and avoid conflicting concurrent managed-memory mutations within the same user's memory ownership boundary while permitting bounded concurrent processing for different users.
- **Applicability:** Mimir-coordinated ingestion and resulting provider-managed extraction and consolidation; no user-data deletion coordination in V1.
- **Rationale:** Avoid nondeterministic results from concurrent updates to one user's evolving managed knowledge while preserving independent user progress (D01-11, D01-17, D01-25).
- **Allocation:** Durable ingestion coordination and provider integration; Sections 2.6, 7 and backend SDD.
- **Verification:** Submit concurrent eligible turns from one user and independent turns from other users; demonstrate stable per-owner processing order and no overlapping conflicting mutations. Interrupt a mutation with ambiguous outcome; verify subsequent conflicting work is held until safe resolution without requiring global serialization.

#### SYS-FR-070 — Reliable ingestion delivery and reconciliation

- **Requirement:** Mimir MUST durably track the processing outcome of eligible memory-ingestion obligations, recover unfinished work after service interruption and prevent unsafe automatic replay of memory operations with ambiguous external outcomes.
- **Applicability:** Ingestion delivery attempts, retries, reconciliation and terminal processing outcomes.
- **Rationale:** Achieve reliable durable delivery without assuming exactly-once external execution or inventing provider success (D01-17, SYS-FR-068–SYS-FR-069).
- **Allocation:** Ingestion ledger and execution coordination; Sections 2.6, 7, 10–11 and backend SDD.
- **Verification:** Exercise duplicate delivery attempts, failure before provider invocation, known retryable rejection, restart during a mutation and response loss after a potential provider-side commit. Verify durable deduplication of obligations for the same exact source turn, bounded safe retry, recovery and explicit unresolved/ambiguous outcome rather than unsafe automatic replay or fabricated success.

#### SYS-FR-071 — Independent memory workload execution

- **Requirement:** Mimir MUST execute managed-memory model workloads using their independently configured and authorized generation and embedding configurations, without implicitly inheriting the conversational model's provider selection, credentials or billing arrangement.
- **Applicability:** Model-assisted extraction/consolidation and embeddings used by ingestion and retrieval.
- **Rationale:** Preserve fully local operation, explicit remote-model choices and user-owned credentials while maintaining stable embedding compatibility (D01-10, D01-13–D01-14, SYS-FR-032, SYS-FR-037, SYS-FR-042–SYS-FR-043).
- **Allocation:** Managed-memory provider and model workload configuration; Sections 7–9 and backend SDD.
- **Verification:** Change conversational model/provider without changing memory generation or embedding configuration; exercise local-only operation with no remote credentials and no remote model requests. Verify independently authorized remote generation where supported, correct owner credentials, local embeddings and absence of implicit fallback to another provider or environment credential.

#### SYS-FR-072 — Semantic memory retrieval

- **Requirement:** Mimir MUST support bounded semantic retrieval of relevant managed memories for an authenticated user through the provider-neutral memory boundary.
- **Applicability:** Context assembly for conversational and standalone inference and authorized retrieval by the backend.
- **Rationale:** Provide relevant durable knowledge beyond the immediate conversation without implementing separate application-owned vector search (D01-17, SYS-FR-052, SYS-FR-057).
- **Allocation:** Managed-memory provider and context gathering; Sections 5–7, 9 and backend SDD.
- **Verification:** Query representative facts and preferences; verify bounded owner-scoped results in provider relevance order with identity, content and available metadata. Distinguish empty results from retrieval failure. Do not assume comparable scores across providers.

#### SYS-FR-073 — Cross-project memory relevance

- **Requirement:** Mimir MUST support retrieval of relevant managed memories across an owning user's conversations and projects. Project association MUST operate as a soft relevance signal rather than a mandatory memory partition.
- **Applicability:** Retrieval for project-associated and unassociated conversation or standalone contexts.
- **Rationale:** Preserve personal knowledge across organizational groupings without creating new tenant boundaries or silently excluding relevant unassociated memory (D01-16–D01-17, SYS-FR-017, SYS-FR-052).
- **Allocation:** Managed-memory integration and context gathering; provider capability validation in Section 9 and backend SDD.
- **Verification:** Ingest representative knowledge in different projects and outside a project; demonstrate cross-project relevance and soft affinity where supported without exposing another user's records. Confirm the selected provider can meet the approved relevance policy; unresolved capability gaps require review, not a custom reranking engine.

#### SYS-FR-074 — Memory identity and provenance

- **Requirement:** Mimir MUST maintain sufficient provider-neutral memory identity and ownership information to support authorized retrieval and inspection. Mimir MUST preserve available and reliable source provenance without requiring every managed memory to remain linked to an existing canonical conversation or message.
- **Applicability:** Current provider-visible managed-memory records and available provenance from ingestion and subsequent consolidation.
- **Rationale:** Preserve interpretable, user-owned managed knowledge without imposing a second canonical memory registry or fabricating complete lineage after provider consolidation (D01-17, D01-21, D01-25, SYS-FR-029, SYS-FR-062).
- **Allocation:** Managed-memory provider adaptation, ownership enforcement and context provenance; Sections 7–8 and backend SDD.
- **Verification:** Retrieve and browse current records before and after consolidation; verify correct owner and current identity, preserve reliably available provenance and distinguish unavailable source references from verified provenance. Reject conflicting or uncertain ownership; do not require a complete source-to-memory graph.

#### SYS-FR-075 — Consistent embedding configuration

- **Requirement:** Mimir MUST maintain compatible embedding generation and retrieval configurations for managed-memory indexes and MUST prevent the unintended mixing of incompatible embedding representations.
- **Applicability:** Model, vector representation, dimensions and other relevant index/embedding compatibility characteristics; configuration changes, recovery and migration.
- **Rationale:** Preserve semantic retrieval integrity independently of conversational model and memory extraction model choice (SYS-FR-042, SYS-FR-071).
- **Allocation:** Managed-memory and embedding provider configuration; Sections 7, 9 and 11; backend SDD.
- **Verification:** Exercise compatible and incompatible configurations, conversational model switches and a controlled embedding migration of current memories; verify incompatible representations are rejected rather than mixed, including incompatible configurations with equal vector dimensions. Qdrant and Qwen3-Embedding-4B are historical candidates for validation, not independently finalized technology selections.

#### SYS-FR-076 — User-owned memory browsing

- **Requirement:** Mimir MUST allow an authenticated user to browse their own current managed-memory records through a bounded, provider-neutral interface.
- **Applicability:** Read-only access to current managed-memory identity, content and available metadata through the canonical backend.
- **Rationale:** Provide minimal user-visible oversight of acquired knowledge without authorizing manual mutation, audit history or deletion (D01-21 as amended by D01-25).
- **Allocation:** Managed-memory integration and canonical client-facing interface; Sections 2.7, 6, 8 and backend SDD; client presentation in future client SDDs.
- **Verification:** Browse multiple pages or equivalently bounded result sets of owned current memories, including empty state and incomplete optional metadata; reject unauthorized access and distinguish provider unavailability from an empty result. No user mutation operation is exposed.

#### SYS-FR-077 — Individual managed-memory deletion

- **Requirement:** Deferred by D01-25 (2026-12-21); no active V1 implementation obligation.
- **Applicability:** Future-version design only; the reviewed proposal concerned owner-authorized permanent deletion of an individually identified managed-memory record.
- **Rationale:** Defer irreversible application-level deletion and its semantic consistency obligations while retaining read-only browsing and provider-managed consolidation.
- **Allocation:** Deferred; no V1 deletion endpoint or user-facing mutation capability is assigned.
- **Verification:** No positive V1 acceptance obligation for this identifier; verify exclusion through D01-25. Retain the identifier for future review.

#### SYS-FR-078 — Memory deletion and ingestion consistency

- **Requirement:** Deferred by D01-25 (2026-12-21); no active V1 implementation obligation.
- **Applicability:** Future-version design only; the reviewed proposal concerned coordinating permanent memory deletion with queued, in-flight and subsequent ingestion.
- **Rationale:** Avoid deletion-specific coordination across independently authoritative conversation and memory stores. Ordinary ingestion ordering, recovery and reconciliation remain active in SYS-FR-068–SYS-FR-070.
- **Allocation:** Deferred; no V1 deletion fences, tombstones, semantic erasure or deletion-specific reconciliation mechanisms are assigned.
- **Verification:** No positive V1 acceptance obligation for this identifier; verify exclusion through D01-25. Retain the identifier for future review.

#### SYS-FR-079 — Full user memory purge

- **Requirement:** Deferred by D01-25 (2026-12-21); no active V1 implementation obligation.
- **Applicability:** Future-version design only; the reviewed proposal concerned full owner-scoped managed-memory purge in conjunction with permanent account deletion.
- **Rationale:** Defer cross-store account purge and deletion-specific restoration safety; retain ownership, account disablement and coordinated recoverability.
- **Allocation:** Deferred; no V1 purge workflow, purge interface or deletion-specific restore mechanism is assigned.
- **Verification:** No positive V1 acceptance obligation for this identifier; verify exclusion through D01-25. Retain the identifier for future review.

#### SYS-FR-080 — Memory availability and processing observability

- **Requirement:** Mimir MUST treat managed-memory ingestion as eventually consistent and MUST provide meaningful visibility into memory availability, ingestion failures and degraded memory operation without representing incomplete or unsuccessful processing as successful memory persistence.
- **Applicability:** Pending, processing, successful (including no memory change), failed or ambiguous ingestion; retrieval availability and optional-context degradation.
- **Rationale:** Retain usable inference during optional memory outages and truthful visibility distinct from conversational completion (SYS-FR-061–SYS-FR-062, SYS-FR-068–SYS-FR-070).
- **Allocation:** Backend execution, managed-memory status and operational observability; Sections 2.6–2.7, 8, 10–11 and backend SDD.
- **Verification:** Exercise slow, failed and ambiguous ingestion, unavailable memory and successful empty retrieval. Verify conversation completion remains independent, owner-visible status is truthful, authorized operational diagnostics distinguish outcomes and sensitive content or credentials are not exposed. Ownership failures remain fail-closed; no standalone job-management UI is implied.

#### SYS-FR-081 — Managed-memory portability and recoverability

- **Requirement:** Mimir MUST support coordinated backup and restoration of the persistent state required by its selected managed-memory provider and MUST establish a controlled means of enumerating current provider-visible managed memories for supported migration and maintenance operations.
- **Applicability:** Deployment-authorized backup, restoration and controlled provider or embedding migration/maintenance.
- **Rationale:** Preserve user knowledge and provider replaceability without promising universal portable provider internals or replaying historic interactions as a migration strategy (D01-10, D01-23–D01-25, SYS-FR-065, SYS-FR-075).
- **Allocation:** Provider integration, deployment maintenance and data lifecycle; Sections 2.8, 7–9, 11 and backend SDD.
- **Verification:** Back up and restore all required provider-owned persistent state with coordinated application archive and ingestion state, verify owner isolation and recoverability of current records, and demonstrate complete controlled enumeration or explicit failure. Validate migration for the supported source/target combination; deletion-specific replay/fences and guarantees of universal provider migration are outside V1.

#### Reviewed behavioral policies and design boundaries

| Policy | Disposition and requirement relationship |
|---|---|
| Authority | Mimir owns canonical conversation and execution records, authorization, durable ingestion obligations and assembly of working context. Mem0 initially owns the semantic managed-memory lifecycle and persistent memory representation. There is no second canonical memory store or parallel semantic index maintained by Mimir (SYS-FR-063–SYS-FR-065). |
| Ingestion source | Process exact newly committed eligible user/assistant turns, not full conversation transcripts or inherited history alone. Branch/regeneration success can create a new eligible turn; failed, cancelled, provisional or standalone work cannot. Archiving and reassignment create no new ingestion obligation (SYS-FR-067, SYS-FR-029). |
| Durable handoff | Establish the obligation atomically with successful source-turn finalization. External provider calls occur outside the finalization transaction. At-least-once delivery attempts, application-level deduplication and safe retry/reconciliation are distinct from exactly-once provider mutation. No separate broker or distributed infrastructure is required by this policy (SYS-FR-068–SYS-FR-070, D01-24). |
| Processing order | Maintain a stable per-owner ingestion order with serialized conflicting mutations; allow bounded independent-user concurrency. An unresolved ambiguous mutation holds later conflicting work until safely reconciled. Exact ordering keys, leases, retries and accepted-work treatment during account disablement or credential changes remain downstream (SYS-FR-069–SYS-FR-070). |
| Model workloads | Fully local memory generation and retrieval are required; independently authorized remote memory generation is feasibility-dependent. Retain local embedding direction; neither chat-provider switch nor billing-route change implicitly changes memory workload credentials or embedding representation. Explicit authorized workload configuration governs remote data transfer (SYS-FR-032, SYS-FR-042–SYS-FR-043, SYS-FR-071, SYS-FR-075). |
| Retrieval | Bounded semantic retrieval within the owner's memory; project affinity remains soft, not a mandatory partition. Preserve provider relevance order and available provenance; no bespoke reranking, hybrid search or fallback custom vector search (SYS-FR-052, SYS-FR-072–SYS-FR-074). |
| User-facing memory | Minimal read-only browsing of current owned records. No manual create/edit, individual deletion, natural-language forgetting, source-aware erasure, or full user memory purge. Provider-managed correction/consolidation is expressly retained (D01-21, D01-25, SYS-FR-064, SYS-FR-076). |
| Conversation and account lifecycle | Canonical conversation history persists; archive/restore and account disablement/reactivation remain reversible. Archiving does not implicitly modify existing managed memories or prevent retrieval of otherwise relevant memory. No application-level destructive user-data operations, cross-store purge or deletion-specific restoration/fence design in V1 (D01-25, SYS-FR-010, SYS-FR-022, SYS-FR-029). |
| Observability and recovery | Distinguish completed inference from memory availability and eventual ingestion outcome. Preserve coordinated recoverability of application and provider state and user isolation; do not replay historical conversations merely to reconstruct memory (SYS-FR-080–SYS-FR-081). |

#### Managed-memory provider feasibility and technology review inputs

Mem0 is selected as the initial provider by D01-17, subject to validation of the approved capability baseline before implementation. Historical Qdrant and Qwen3-Embedding-4B configurations are inputs to Section 9. Public provider documentation and historical artifacts are informative only; a supported pinned configuration must be established and tested rather than assuming that current defaults or provider capabilities fulfill this architecture. In particular, fully local operation requires explicit local workload configuration and verification that no remote requests occur.

| Feasibility concern | Required validation |
|---|---|
| Self-hosted state and local execution | Demonstrate persistence and restart recovery, local generation with no remote credentials or model requests, local compatible embeddings, and controlled configuration. |
| Independently authorized remote generation | Establish supported configuration paths and owner-specific credential isolation for any offered remote memory-generation route; validate no implicit provider, credential or billing fallback. If unsupported, obtain an explicit design disposition rather than bypassing ownership or local-mode constraints. |
| Ownership and isolation | Demonstrate isolation for ingestion, retrieval, read-only browsing and supported maintenance, including concurrent users and failure cases; inability to meet this is a release blocker. |
| Extraction and consolidation behavior | Verify representative fact extraction, correction and consolidation, including legitimate no-change outcomes. Do not assume precisely deterministic semantic outputs or implement an alternative extraction engine. |
| Retrieval and browse | Validate bounded owner-scoped semantic results and read-only browsing, soft project affinity and cross-project access, stable usable identity and available provenance. Escalate unsupported requirements. |
| Mutation delivery and recovery | Demonstrate per-owner ordering, safe delivery and failure/ambiguity handling under provider interruptions; establish supported reconciliation capabilities without assuming external exactly-once execution. |
| Backup, restore and portability | Identify all required provider-owned persistent state; verify coordinated recovery, completeness of enumeration, owner isolation and a controlled supported migration approach. |

Informative provider references (subject to pinned-version review): [Mem0 open-source configuration](https://github.com/mem0ai/mem0/blob/main/docs/open-source/configuration.mdx), [Mem0 open-source Python quickstart](https://github.com/mem0ai/mem0/blob/main/docs/open-source/python-quickstart.mdx). These references do not establish that feasibility testing has already occurred.

#### Deferred design decisions and downstream dependencies

| Concern | Assigned design boundary |
|---|---|
| Exact eligibility, source-turn identity, atomic finalization and ingestion obligation | Sections 2.6, 7 and backend SDD. |
| Durable processing order, claim/lease and retry/reconciliation policy, account disablement, credential changes and worker recovery | Sections 2.6, 7–8, 10–11 and backend SDD. |
| Exact provider-neutral operation contracts, browse pagination, memory identity, provenance representation and capability validation | Sections 2.7, 5–9 and backend SDD. |
| Exact embedding compatibility constraints, model/provider configuration and controlled migration | Sections 7, 9 and 11 and backend SDD. |
| Memory degradation, bounded processing, operational status, redaction and quality evidence | Sections 2.7, 3, 8, 10–11, 13 and backend SDD. |
| Coordinated persistent-state retention, ordinary bounded operational cleanup, backup, restore and supported export | Sections 2.8, 7, 9–11 and backend SDD. |
| Application-level deletion, account purge, deletion-specific fences, semantic erasure and restore reconciliation | Deferred beyond V1 under D01-25; not downstream V1 design obligations. Consider only in a future approved scope revision. |

Section 2.5 is complete at the functional-requirement level, subject to the approved non-destructive lifecycle. Detailed architecture, provider feasibility, implementation and verification remain pending.

### 2.6 Execution management

**Status:** Owner-approved, 2026-12-22. All twenty-two requirements SYS-FR-082–SYS-FR-103 and their reviewed behavioral interpretations were approved without modification or additional considerations.

The execution baseline reconciles the original Mimir design (especially `STATE_MACHINES.md`, `docs/decisions/FINAL_V1.md`, backend architecture, runtime/database and API designs, and briefs T07, T12, T16–T19, T21–T23, T27 and T32–T33) with Sections 1 and 2.1–2.5. Historical implementation mechanisms and numerical policies are design inputs, not independently approved technical specifications. Retain the logical distinction between interactive inference execution and durable asynchronous background-work coordination. Both rely on authoritative durable execution state; this does not require separate processes, deployments, a message broker or distributed coordination. D01-25 excludes permanent user-data deletion, account purge and deletion-specific fences, but does not remove ordinary execution authority, lease fencing, revocation, or operational cleanup requirements.

#### SYS-FR-082 — Unified durable inference execution

- **Requirement:** Mimir MUST represent every accepted conversational or standalone inference operation as an independently identifiable, durable execution run. Both execution types MUST use a common inference execution lifecycle.
- **Applicability:** Conversational and standalone inference across all supported model providers.
- **Rationale:** Avoid separate execution architectures for persistent conversations and one-shot requests (D01-18, SYS-FR-030, SYS-FR-044).
- **Allocation:** Execution management and inference integration.
- **Verification:** Execute both run types and verify equivalent lifecycle, cancellation, status and recovery behavior without creating conversation records for standalone inference.

#### SYS-FR-083 — Atomic execution acceptance

- **Requirement:** Mimir MUST atomically establish the durable state necessary to execute an accepted inference operation. Conversational acceptance MUST include the applicable canonical user message, execution run and operation identity before inference begins.
- **Applicability:** All inference submissions, including generation associated with branching, editing and regeneration.
- **Rationale:** Prevent accepted work from becoming disconnected from its persistent source information (SYS-FR-021, SYS-FR-023–SYS-FR-027).
- **Allocation:** Conversation management, execution management and persistent-state coordination.
- **Verification:** Simulate failures during acceptance and verify that an operation is either durably accepted in its entirety or is not accepted. For standalone inference verify that its run, protected execution input and operation identity are established atomically without canonical conversation history.

#### SYS-FR-084 — Idempotent execution acceptance

- **Requirement:** Mimir MUST prevent unintended duplicate execution when an already accepted operation is retransmitted within its supported recovery lifecycle. Reuse of an operation identity with materially different request content MUST be rejected.
- **Applicability:** Conversational and standalone submissions and operations that create resources and initiate inference.
- **Rationale:** Prevent duplicate messages, generation runs and potentially billable provider requests (SYS-FR-027, SYS-FR-041, SYS-FR-046).
- **Allocation:** Execution acceptance and operation identity management.
- **Verification:** Submit identical and conflicting requests using the same operation identity; verify that identical accepted requests resolve to the original execution and conflicting requests are rejected. Confirm that accepted replay is resolved before evaluating changed conversation version or model configuration.

#### SYS-FR-085 — Accepted-operation recovery

- **Requirement:** Mimir MUST allow an authenticated user to recover the identity and acceptance status of their previously submitted operations without requiring retransmission of the original request content.
- **Applicability:** Recoverable creation and inference operations.
- **Rationale:** Allow recovery after loss of acknowledgement or unexpected client termination (SYS-FR-027, SYS-FR-084).
- **Allocation:** Execution management and canonical backend interfaces.
- **Verification:** Interrupt a client immediately after backend acceptance and recover the original operation using its identity alone. Verify owner isolation, known acceptance, known expiry and unknown outcomes where distinguishable; unknown does not prove a request was never accepted.

#### SYS-FR-086 — Authoritative execution lifecycle

- **Requirement:** Mimir MUST maintain an authoritative execution lifecycle for every accepted inference run. Each run MUST reach at most one authoritative terminal outcome, and its terminal outcome MUST NOT subsequently be overwritten.
- **Applicability:** Conversational and standalone inference.
- **Rationale:** Provide consistent execution semantics independently of provider behavior and client connectivity (SYS-FR-044–SYS-FR-046).
- **Allocation:** Execution management.
- **Verification:** Exercise valid and invalid lifecycle transitions, including competing completion, failure, cancellation and interruption events. Confirm that pending execution can terminate without entering running and terminal outcomes remain immutable.

#### SYS-FR-087 — Conversation execution exclusivity

- **Requirement:** Mimir MUST prevent more than one nonterminal generation run from existing simultaneously within the same conversation. Independently owned or branched conversations MAY execute concurrently, subject to applicable resource and ownership constraints.
- **Applicability:** Persistent conversations.
- **Rationale:** Prevent ambiguous message ordering and conflicting assistant responses (SYS-FR-026).
- **Allocation:** Conversation management and execution coordination.
- **Verification:** Submit competing generation requests against the same conversation and against independent conversations; verify the same-conversation constraint and permitted independent bounded concurrency.

#### SYS-FR-088 — Bounded execution concurrency and admission

- **Requirement:** Mimir MUST enforce bounded execution concurrency and pending-work capacity according to available deployment resources and applicable model-provider constraints. Mimir MUST provide an explicit outcome when new work cannot be accepted.
- **Applicability:** Interactive inference and background execution workloads.
- **Rationale:** Prevent resource exhaustion, unbounded queues and uncontrolled contention between users and workloads (D01-11, D01-14, D01-24, SYS-FR-069).
- **Allocation:** Execution coordination and deployment resource management.
- **Verification:** Submit workloads beyond configured concurrency and queue limits and verify controlled acceptance, rejection and continued system responsiveness.

#### SYS-FR-089 — Accepted execution configuration integrity

- **Requirement:** Mimir MUST preserve the applicable accepted model selection, provider connection, workload configuration and context-selection intent throughout an inference run. Subsequent configuration changes MUST NOT silently substitute a different model, provider or billing route.
- **Applicability:** Accepted and queued inference runs.
- **Rationale:** Preserve user intent and prevent unauthorized or unexpected provider consumption (SYS-FR-039–SYS-FR-043, SYS-FR-054).
- **Allocation:** Execution management, inference configuration and context management.
- **Verification:** Change model preferences, provider selection and project instructions after acceptance and verify that execution preserves its applicable accepted configuration. Verify that current authorization restrictions can prevent dispatch.

#### SYS-FR-090 — Client-independent execution

- **Requirement:** Mimir MUST execute accepted inference runs independently of the continued availability of the initiating client or its network connection. Client disconnection MUST NOT implicitly cancel an accepted run.
- **Applicability:** All accepted conversational and standalone inference.
- **Rationale:** Support reliable CLI and future web-client operation without binding backend execution to a transport connection (D01-19, SYS-FR-044–SYS-FR-045).
- **Allocation:** Execution management and client integration.
- **Verification:** Disconnect and terminate initiating clients during execution and verify that authorized backend execution continues independently.

#### SYS-FR-091 — Durable provisional output checkpoints

- **Requirement:** Mimir MUST periodically preserve provisional generation output and associated execution progress in durable execution state. Provisional output MUST remain distinguishable from authoritative completed results.
- **Applicability:** Streaming conversational and standalone inference.
- **Rationale:** Allow meaningful recovery after service interruption without persisting each generated token as a canonical message revision (SYS-FR-021, SYS-FR-044).
- **Allocation:** Execution management and operational persistence.
- **Verification:** Interrupt generation after partial output has been checkpointed and verify recovery of the last durable checkpoint without representing it as a completed result. Durable persistence of every streamed token is not required.

#### SYS-FR-092 — Atomic successful execution finalization

- **Requirement:** Mimir MUST atomically commit the authoritative result and successful terminal state of an inference run. Successful eligible conversational finalization MUST also establish its durable managed-memory ingestion obligation.
- **Applicability:** Successfully completed conversational and standalone inference.
- **Rationale:** Prevent inconsistencies between execution status, canonical conversation history and managed-memory ingestion (SYS-FR-021, SYS-FR-067–SYS-FR-068).
- **Allocation:** Execution management, conversation persistence and memory-ingestion coordination.
- **Verification:** Inject failures at finalization boundaries and verify that no successful run exists without its authoritative result or applicable ingestion obligation. Verify standalone success creates neither a canonical assistant revision nor an ingestion obligation; its authoritative result is protected temporary execution state.

#### SYS-FR-093 — Authoritative execution inspection

- **Requirement:** Mimir MUST allow authenticated users to inspect their owned inference runs and retrieve their authoritative execution status, available provisional output, completed results and relevant failure information.
- **Applicability:** Active, completed, failed, cancelled and interrupted runs within their supported recovery lifecycle.
- **Rationale:** Establish the backend as the authoritative source of execution state (SYS-FR-001, SYS-FR-086, SYS-FR-091).
- **Allocation:** Execution management and canonical backend interfaces.
- **Verification:** Inspect owned executions throughout their lifecycle, including after application restart; verify that unauthorized access is rejected and authoritative outcomes can be established without receipt of every streaming event.

#### SYS-FR-094 — Recoverable streaming observation

- **Requirement:** Mimir MUST support attachment and reattachment to an owned inference run through a coherent execution snapshot followed by ordered live updates. Mimir MUST prevent silent loss or duplication of output during the snapshot-to-live transition.
- **Applicability:** Streaming observation of conversational and standalone inference.
- **Rationale:** Allow clients to recover their presentation state without restarting inference (SYS-FR-044, SYS-FR-090–SYS-FR-093).
- **Allocation:** Execution observation and communication architecture.
- **Verification:** Attach and reconnect clients while generation is active, including during concurrent output production and terminal completion. Verify coherent replacement snapshots, ordered subsequent updates, explicit recovery from stream loss and no durable historical token replay assumption. After backend interruption, disclose any loss of uncheckpointed provisional output.

#### SYS-FR-095 — Explicit and idempotent execution cancellation

- **Requirement:** Mimir MUST support explicit, owner-authorized and idempotent cancellation requests for nonterminal inference runs. Cancellation and competing terminal outcomes MUST be resolved consistently without overwriting an already committed terminal result.
- **Applicability:** Pending and running conversational and standalone inference.
- **Rationale:** Provide reliable execution control across local and remote providers (SYS-FR-045, SYS-FR-086).
- **Allocation:** Execution management and inference-provider integration.
- **Verification:** Exercise repeated cancellation, cancellation before execution, cancellation during execution and concurrent cancellation and completion. Distinguish cancellation request from confirmed terminal outcome and propagate cancellation through the provider's supported mechanism.

#### SYS-FR-096 — Interrupted execution recovery

- **Requirement:** Mimir MUST recover durable execution state following application or host interruption and reconcile nonterminal runs without silently repeating potentially executed inference operations.
- **Applicability:** Pending and running inference runs affected by service interruption.
- **Rationale:** Preserve execution evidence and prevent unintended duplicate generation or provider charges (SYS-FR-046, SYS-FR-086, SYS-FR-091).
- **Allocation:** Execution management and operational recovery.
- **Verification:** Interrupt Mimir before provider invocation, during generation and during finalization; verify accurate recovery of run state and absence of unsafe replay, including ambiguous invocation and committed completion cases.

#### SYS-FR-097 — Bounded and safe inference retry

- **Requirement:** Mimir MUST restrict automatic inference retries to bounded circumstances in which repeating the operation is demonstrably safe. Mimir MUST NOT automatically retry an operation that may have generated output, incurred duplicate charges or produced an ambiguous externally executed outcome.
- **Applicability:** Provider failures during conversational and standalone inference.
- **Rationale:** Protect execution integrity and user-owned provider allowances and billing arrangements (SYS-FR-041, SYS-FR-046).
- **Allocation:** Execution management and inference failure normalization.
- **Verification:** Exercise known pre-dispatch failures, permanent failures, rate-limit responses and ambiguous provider interruptions. Verify absence of unsafe replay or automatic provider switching, including a possibly executed remote request that produced no observed output.

#### SYS-FR-098 — Durable background-work coordination

- **Requirement:** Mimir MUST maintain durable execution obligations for accepted asynchronous background work independently of the availability of an executing worker. Accepted work MUST remain recoverable until its outcome is resolved according to the applicable lifecycle policy.
- **Applicability:** Managed-memory ingestion and applicable authorized background maintenance.
- **Rationale:** Prevent loss of background work during service interruptions (SYS-FR-068–SYS-FR-070).
- **Allocation:** Background execution coordination.
- **Verification:** Interrupt the application between job establishment, worker claim and completion and verify recovery of accepted obligations.

#### SYS-FR-099 — Exclusive execution claims and stale-worker protection

- **Requirement:** Mimir MUST prevent conflicting workers from independently committing outcomes for the same execution obligation. A worker whose execution authority has expired or been superseded MUST NOT commit stale checkpoints, execution outcomes or conflicting state changes.
- **Applicability:** Concurrent execution workers and recovery of interrupted work.
- **Rationale:** Prevent duplicate or contradictory state changes when workers fail or lose execution authority (SYS-FR-069–SYS-FR-070, SYS-FR-086).
- **Allocation:** Execution coordination and durable-state enforcement.
- **Verification:** Simulate competing claims, expired execution authority and stale completion attempts. Execution fencing is distinct from deletion fencing excluded by D01-25; rejecting a stale local commit does not undo an external provider side effect.

#### SYS-FR-100 — Background retry and reconciliation

- **Requirement:** Mimir MUST distinguish successfully resolved background work from retryable failures, permanent failures and ambiguous external outcomes. Automatic background retries MUST be bounded and MUST NOT repeat potentially completed external mutations without safe reconciliation.
- **Applicability:** Background execution, particularly managed-memory ingestion.
- **Rationale:** Preserve processing reliability without assuming exactly-once external provider execution (SYS-FR-069–SYS-FR-070).
- **Allocation:** Background execution coordination and managed-memory integration.
- **Verification:** Simulate transient failures, permanent failures, lost worker authority and a provider mutation whose acknowledgement is lost. Verify that unresolved ambiguous mutation blocks subsequent conflicting owner work until safe resolution and independent users may continue.

#### SYS-FR-101 — Account lifecycle execution control

- **Requirement:** Mimir MUST prevent new execution dispatch for a disabled account and MUST reconcile already accepted or executing work affected by account disablement without destroying persistent user information.
- **Applicability:** Conversational inference, standalone inference and background work associated with disabled accounts.
- **Rationale:** Enforce account disablement while respecting the non-destructive lifecycle established by D01-25 (SYS-FR-010).
- **Allocation:** Account management, execution coordination and security enforcement.
- **Verification:** Disable an account with pending inference, active inference and pending or active memory ingestion; verify access restrictions, prevention of new dispatch, preservation of persistent information and durable ingestion obligations, accurate reconciliation and revalidation before resumption of held background work on reactivation. Verify terminated inference is not silently regenerated.

#### SYS-FR-102 — Provider connection lifecycle execution control

- **Requirement:** Mimir MUST revalidate the applicable provider authorization before initiating provider execution. Removal, disablement or invalidation of a provider connection MUST NOT result in unauthorized execution, silent credential substitution or automatic switching to an alternative billing route.
- **Applicability:** Pending, active and retrying inference and memory-processing workloads requiring external provider authorization.
- **Rationale:** Enforce user-owned provider credentials and explicit inference selection (SYS-FR-036–SYS-FR-037, SYS-FR-041–SYS-FR-043, SYS-FR-071).
- **Allocation:** Provider connection management, inference integration and execution coordination.
- **Verification:** Disable, remove or replace a provider connection while associated work is pending or running and verify correct authorization and recovery behavior, including truthful reconciliation of already dispatched external requests.

#### SYS-FR-103 — Controlled execution shutdown

- **Requirement:** Mimir MUST support controlled service shutdown that stops accepting or dispatching new work, preserves durable execution state and establishes recoverable outcomes for unfinished execution obligations.
- **Applicability:** Planned shutdown, application upgrade and operational maintenance.
- **Rationale:** Protect execution and memory-ingestion integrity during routine deployment operations (D01-24, SYS-FR-096, SYS-FR-098–SYS-FR-100).
- **Allocation:** Execution coordination and deployment lifecycle management.
- **Verification:** Initiate shutdown while inference and memory ingestion are pending or executing; restart and verify consistent recovery without lost obligations or unsafe replay.

#### Reviewed behavioral policies and design boundaries

| Concern | Approved functional interpretation |
|---|---|
| Execution architecture | Common inference executor for conversation and standalone run kinds; separate logical coordination of interactive inference and asynchronous background work. Both use durable authoritative execution state. No separate inference engine for standalone work and no requirement for a separate broker or distributed infrastructure (SYS-FR-082, SYS-FR-098, D01-24). |
| Acceptance and idempotency | Establish applicable source user message (or protected temporary standalone input), run and operation identity atomically before inference. For previously accepted matching operations, resolve replay before new conversation-version or model-configuration validation. Reject conflicting reuse. Recovery identifies accepted work without prompt retransmission; unknown lookup is not proof of nonacceptance. Distinguish known expiry where retained evidence permits (SYS-FR-083–SYS-FR-085). |
| Run lifecycle | Pending, running and completed/failed/cancelled/interrupted are the retained conceptual states. Pending can also terminate before running. Exactly one authoritative terminal commit can win; terminal outcomes are immutable. Exact transitions and state representations belong in the backend SDD (SYS-FR-086). |
| Scheduling and limits | At most one nonterminal generation per conversation; independent conversations can proceed concurrently within resource limits. Independently configurable limits for interactive inference, background memory processing, provider/runtime capacity and standalone concurrency. Protect accepted durable work within bounded admission policies; exact resource accounting, queue configuration and fairness mechanisms remain downstream (SYS-FR-087–SYS-FR-088). |
| Accepted configuration | Preserve applicable accepted history/context-selection intent, model, connection, workload configuration and billing route while revalidating current authorization before execution. Ordinary preference changes do not substitute another provider/model. Memory retrieval remains subject to approved eventual-consistency policy (SYS-FR-054, SYS-FR-089, SYS-FR-102). |
| Persistence and finalization | Persist accepted conversational user content even when inference does not complete successfully. Checkpoint provisional output separately; no durable token-by-token archive obligation. A terminal success commits authoritative result, terminal state and applicable eligible memory-ingestion obligation atomically for a conversational run; standalone success commits its protected bounded-retention result and terminal state without conversation history or ingestion. External provider calls occur outside finalization transactions; memory processing remains asynchronous (SYS-FR-021, SYS-FR-067–SYS-FR-068, SYS-FR-091–SYS-FR-092). |
| Observation and reconnection | A client can disconnect without cancelling the run, recover its current authoritative status and attach to a coherent replacement snapshot followed by ordered live updates without silent gaps or duplicates. Terminal completion becomes observable only as an authoritative committed outcome. No durable replay of every token; after interruption the last durable checkpoint may contain less provisional output than a client previously observed. Surface the limitation truthfully. Slow or failed observers must not own run execution; exact buffer/transport semantics remain downstream (SYS-FR-090–SYS-FR-094). |
| Cancellation | Owner-authorized explicit cancellation is idempotent and distinct from disconnection. Cancellation request is not terminal confirmation. Before dispatch, cancellation can terminate without invoking the provider; after dispatch, propagate cancellation where supported and reconcile the canonical terminal race without overwriting a terminal commit. Remote processing and charges already incurred may not be reversible (SYS-FR-045, SYS-FR-095). |
| Interrupted inference | Provably undispatched accepted work may proceed after revalidation. If provider invocation may have started, do not automatically regenerate. Preserve available checkpoints, reconcile uncertainty, recover already committed final results and report the authoritative outcome (SYS-FR-096). |
| Safe retry | Permit only bounded demonstrably safe retries. Absence of observed text output does not prove a remote provider did not execute or bill the request. No automatic provider substitution, billable fallback or replay of ambiguous external outcomes (SYS-FR-041, SYS-FR-046, SYS-FR-097). |
| Background execution | Maintain recoverable obligations, current exclusive execution authority and stale-worker protection. Per-owner memory mutation ordering and independent-user concurrency remain required. Distinguish success, retryable and permanent failure, and reconciliation-required ambiguity; unresolved ambiguous mutation holds conflicting owner work until safe resolution. No blind replay or assumed exactly-once provider mutation (SYS-FR-068–SYS-FR-070, SYS-FR-098–SYS-FR-100). |
| Account disablement | Pending inference terminates without new provider dispatch; request cancellation of running inference and reconcile outcome. Hold pending memory ingestion without discarding durable obligations; reconcile already dispatched mutations. Retain persistent conversations, memories and user information. Reactivation requires revalidation before held background work resumes; no silent regeneration of terminated inference. No account-purge workflow (D01-25, SYS-FR-010, SYS-FR-101). |
| Provider connection lifecycle | Revalidate before initiating provider execution. Disabled, invalid or removed connections cannot authorize new dispatch. Renewal/replacement of credentials for the same logical previously authorized connection may permit work under an approved revalidation policy; no silent connection or billing-route change. Already dispatched work can still complete, so reconcile its outcome truthfully. Detailed pending/running work transitions, credential identity, billing-route validation and binding policy remain downstream (SYS-FR-102). |
| Controlled shutdown | Stop new acceptance/dispatch during planned shutdown; preserve durable state, establish recoverable unfinished-work outcomes and apply restart policy rather than losing work or silently repeating external operations (SYS-FR-103). |

#### Historical technology and operational policy review inputs

The following original choices are review inputs; operation identity and standalone-result retention periods have since been approved in Section 2.8. Other parameters remain candidates for the assigned review, and no component deployment topology is authorized by the table.

| Concern | Historical candidate | Assigned design review |
|---|---|---|
| Durable background-work coordination | PostgreSQL-backed queue with short transactions, claim locks and leases (including SKIP LOCKED as candidate); no dedicated broker | Sections 5, 7, 9 and backend SDD |
| Worker claim lease and heartbeat | 2-minute lease; 30-second heartbeat | Backend SDD; operational constraints in Sections 3 and 11 |
| Background retry scheduling | 5 attempts; initial 5-second backoff capped at 5 minutes | Backend SDD; Section 11 |
| Operation identity retention and expired evidence | Approved in Section 2.8: 30 days from resolution plus additional 30-day known-expiry evidence; unresolved evidence preserved (SYS-FR-126–SYS-FR-127) | Sections 6–8, 11 and backend SDD for detailed mechanisms |
| Standalone result retention | Approved in Section 2.8: seven days from authoritative terminal outcome (SYS-FR-124), preserving active/unresolved evidence | Sections 6–8, 11 and backend SDD for detailed mechanisms |
| Streaming transport | REST and SSE with replace-all snapshot and coherent live handoff | Section 6 and backend SDD |
| Checkpoint frequency | Configurable | Section 3 and backend SDD |

#### V1 exclusions and downstream dependencies

Distributed execution coordination, dedicated message-broker infrastructure, advanced workload scheduling/GPU orchestration, durable replay of every streaming event, automatic provider failover, automatic regeneration of potentially executed interrupted inference, user-programmable background workflows, the agent harness and skill execution, and destructive user-data lifecycle orchestration are outside V1. The background coordination boundary does not authorize a general-purpose agent execution platform. Execution claims and stale-worker protection remain in scope even though deletion fencing is excluded.

| Concern | Assigned design boundary |
|---|---|
| Exact acceptance, idempotency fingerprints, recovery lookup identity and error semantics, run/operation contracts and compatibility | Sections 2.7, 6–8 and backend SDD. |
| Run and background-job state machines, transaction and claim boundaries, authoritative result/checkpoint representation, atomic eligible-turn finalization, provider invocation and terminal arbitration | Sections 5, 7, 11 and backend SDD. |
| Queue admission, independent workload capacities, resource contention, leases, retry/reconciliation and timeouts | Sections 3, 5, 7, 9–11 and backend SDD. |
| Snapshot-to-live handoff, event sequencing, bounded observer buffering, reconnect and terminal observation | Sections 2.7, 6, 11 and backend SDD; presentation behavior in future client SDDs. |
| Current owner/account/provider authorization, revalidation, disablement and credential changes, external outcome reconciliation | Sections 7–8, 11 and backend SDD. |
| Bounded temporary run state, operation evidence retention, cleanup and coordinated backup/recovery | Section 2.8, Sections 7–8, 11 and backend SDD. |
| Controlled shutdown, startup recovery, diagnostics and actual provider/worker failure-mode validation | Sections 3, 9–11, 13 and backend SDD. |

Section 2.6 is complete at the functional-requirement level. Detailed architecture, lifecycle transitions, provider and persistence mechanisms, operational thresholds, implementation and verification remain pending.

### 2.7 Client interaction

**Status:** Owner-approved, 2026-12-22. All eighteen requirements SYS-FR-104–SYS-FR-121 and their reviewed behavioral interpretations were approved without modification or additional considerations.

This section specifies system-facing capabilities and interface guarantees necessary for independently developed Mimir clients. It reconciles the original CLI/TUI architecture, shared API contracts, `docs/decisions/FINAL_V1.md` and historical CLI-03–CLI-08, CLI-10, CLI-11, CLI-14 and CLI-15 briefs with the approved Sections 1 and 2.1–2.6. Historical wire contracts, deletion operations, local-only inference assumptions and implementation details do not override the revised baseline. The backend remains the single authority for identity, conversation history, inference, working-context assembly, managed-memory coordination and execution state. Client presentation, navigation, selection state and local credential handling belong to the future respective client SDDs. Backend implementation and verification do not require a completed CLI, TUI or web application (D01-19).

#### SYS-FR-104 — Canonical client interface

- **Requirement:** Mimir MUST expose its approved client-facing capabilities through a canonical, provider-neutral backend interface. Clients MUST NOT require direct access to internal databases, managed-memory providers or inference runtimes to perform approved system operations.
- **Applicability:** All supported and future Mimir clients.
- **Rationale:** Preserve one authoritative backend and independently replaceable client implementations (D01-19, D01-23).
- **Allocation:** Backend integration boundary.
- **Verification:** Exercise approved client-facing workflows exclusively through the canonical interface without direct database, Mem0, Qdrant or inference-runtime access. Where supported, an approved provider-specific authorization handoff may interact with the external provider's authentication service, but this does not authorize client-side inference execution bypassing Mimir.

#### SYS-FR-105 — Interface version and compatibility discovery

- **Requirement:** Mimir MUST expose sufficient non-sensitive interface metadata for a client to determine whether it supports the backend's public contract. Interface compatibility MUST be independently identifiable from the backend application's release version.
- **Applicability:** Client initialization, connection establishment and compatibility validation.
- **Rationale:** Allow the backend and clients to evolve independently without silently accepting incompatible interfaces (D01-19, D01-23).
- **Allocation:** Canonical interface and contract governance.
- **Verification:** Connect compatible and incompatible test clients and verify that supported compatibility can be determined explicitly. Confirm discovery does not expose sensitive operational information. A lightweight unauthenticated metadata endpoint is the retained design candidate, subject to Section 6.

#### SYS-FR-106 — Authenticated client interaction

- **Requirement:** Mimir MUST support authenticated client interaction using backend-managed sessions, and MUST enforce applicable ownership and authorization independently for every protected operation, including ongoing streaming observation.
- **Applicability:** Resource retrieval, resource modification, inference, memory browsing, execution observation and recovery.
- **Rationale:** Ensure independent clients cannot bypass identity and isolation requirements (SYS-FR-001, SYS-FR-004–SYS-FR-013).
- **Allocation:** Identity and account management, canonical interfaces and security enforcement.
- **Verification:** Exercise session establishment, renewal, expiration, revocation and concurrent clients, including attempted cross-user resource access and revoked stream access. Exact timing and enforcement of ongoing observation revocation are assigned to Section 8; local client credential storage belongs to client SDDs.

#### SYS-FR-107 — Canonical resource interaction coverage

- **Requirement:** Mimir MUST expose the client-facing operations necessary to interact with approved user-owned resources and capabilities without requiring clients to reproduce backend business logic.
- **Applicability:** Personal account preferences, projects, conversations, message history, provider connections, models, managed-memory browsing and inference runs.
- **Rationale:** Ensure approved backend functionality is usable through independently developed clients (D01-16–D01-19, D01-21, D01-25).
- **Allocation:** Canonical client interfaces and applicable backend subsystems.
- **Verification:** Establish interface coverage and traceability for each approved client-facing requirement. Verify excluded destructive operations have no corresponding V1 application interface; coverage does not imply generic CRUD or public administrative operations.

#### SYS-FR-108 — Bounded and deterministic resource discovery

- **Requirement:** Mimir MUST support bounded, deterministically ordered retrieval of applicable user-owned resource collections. Supported filtering and pagination MUST preserve ownership boundaries and provide sufficient continuation information to retrieve subsequent results.
- **Applicability:** Projects, conversations, message history and managed-memory browsing, as applicable.
- **Rationale:** Support efficient discovery and large histories without unbounded resource responses (SYS-FR-014, SYS-FR-019–SYS-FR-020, SYS-FR-076).
- **Allocation:** Resource management and canonical client interfaces.
- **Verification:** Retrieve collections across multiple pages, apply supported filters, exercise invalid continuation information and verify isolation between users. Validate documented consistency guarantees per resource type; immutable history and mutable provider-managed memory need not have identical traversal semantics.

#### SYS-FR-109 — Canonical conversation resumption and execution discovery

- **Requirement:** Mimir MUST provide sufficient authoritative conversation discovery and execution information to allow a client to resume an existing conversation, including discovery of any associated nonterminal inference run.
- **Applicability:** Opening or resuming persistent conversations.
- **Rationale:** Allow independently developed clients to resume work without maintaining their own authoritative conversation or execution history (SYS-FR-019–SYS-FR-020, SYS-FR-087, SYS-FR-090, SYS-FR-093–SYS-FR-094).
- **Allocation:** Conversation management, execution management and canonical interfaces.
- **Verification:** Open an existing conversation from a newly initialized client, discover its current canonical history and identify and reattach to its active inference run when one exists. Verify deterministic recent-activity discovery of accessible active conversations, with archived conversations excluded from default active discovery.

#### SYS-FR-110 — Complete canonical history retrieval

- **Requirement:** Mimir MUST allow authorized clients to retrieve the complete visible canonical history of a conversation, including its inherited branch history, independently of inference-context limits and client presentation limits.
- **Applicability:** Persistent conversations, including archived and nested branched conversations.
- **Rationale:** Enable complete history inspection and export without requiring clients to reconstruct branch ancestry (SYS-FR-020, SYS-FR-022–SYS-FR-025, SYS-FR-051).
- **Allocation:** Conversation management and canonical interfaces.
- **Verification:** Retrieve a complete nested branch history across multiple pages and verify that inherited and newly appended content is returned in authoritative order. A client can render or export results independently; no separate backend document-generation or file-export service is required.

#### SYS-FR-111 — Explicit inference target selection

- **Requirement:** Mimir MUST allow clients to explicitly identify the intended inference execution type and applicable conversation or project context. Mimir MUST validate the selected resources and MUST NOT silently redirect inference to another conversation or alter project associations.
- **Applicability:** Conversational and standalone inference submissions.
- **Rationale:** Preserve user intent, ownership boundaries and canonical conversation integrity (SYS-FR-016–SYS-FR-017, SYS-FR-049, SYS-FR-053–SYS-FR-054, SYS-FR-082–SYS-FR-083).
- **Allocation:** Client interfaces, conversation management and execution acceptance.
- **Verification:** Submit valid and conflicting conversation/project selections, inaccessible resources and explicit standalone requests; verify deterministic validation and execution behavior. If a supplied project does not match the selected conversation's canonical association, reject the conflicting request rather than implicitly reassigning the conversation.

#### SYS-FR-112 — Project-associated inference initiation

- **Requirement:** Mimir MUST support a recoverable client workflow for creating a persistent conversation within an explicitly selected project and initiating conversational inference within that conversation. Standalone inference MUST remain independently selectable and MUST NOT implicitly create a persistent conversation.
- **Applicability:** New conversational inference and standalone inference.
- **Rationale:** Preserve the original project-oriented one-shot interaction model while distinguishing organizational actions from execution (SYS-FR-016–SYS-FR-017, SYS-FR-027, SYS-FR-053, SYS-FR-083–SYS-FR-085).
- **Allocation:** Conversation management, execution acceptance and canonical client interfaces.
- **Verification:** Initiate inference within a selected project's new conversation; interrupt acceptance and verify recovery without duplicate conversations or generation. Verify an explicit standalone request may use authorized project context without creating a conversation or ingestion obligation. Exact composition into one or multiple recoverable operations remains a contract decision.

#### SYS-FR-113 — Independent client selection state

- **Requirement:** Mimir MUST support multiple authenticated clients independently selecting and interacting with owned conversations and projects without maintaining a globally mutable active-conversation or active-project selection in the backend.
- **Applicability:** Concurrent CLI, TUI and future web clients.
- **Rationale:** Prevent one client's navigation from unintentionally redirecting another client's subsequent requests (SYS-FR-008, SYS-FR-019, SYS-FR-026, SYS-FR-111).
- **Allocation:** Client selection-state management and backend resource validation.
- **Verification:** Select different conversations from two authenticated clients and verify that each continues interacting with its explicitly selected target. Verify clearing a client's selection does not archive, unassign or delete a canonical resource.

#### SYS-FR-114 — Text input and output integrity

- **Requirement:** Mimir MUST support text-based inference requests and responses while preserving their intended content and applicable trust boundaries. Invalid or oversized input MUST produce an explicit validation outcome rather than silent truncation or unintended reinterpretation.
- **Applicability:** Conversational and standalone text inference.
- **Rationale:** Preserve user intent and support interactive and programmatic client use (SYS-FR-021, SYS-FR-040, SYS-FR-050, SYS-FR-055–SYS-FR-056).
- **Allocation:** Canonical interface validation, context management and inference integration.
- **Verification:** Exercise ordinary text, multiline text, Unicode content, empty input, oversized input and user-provided reference text. Confirm user-supplied reference text remains user-level information and does not acquire privileged instruction authority through the client input mechanism.

#### SYS-FR-115 — Client-visible model and provider selection

- **Requirement:** Mimir MUST expose sufficient authorized model, provider-connection and capability information to allow a client to present available inference options and submit an explicit model and provider selection.
- **Applicability:** Local inference, subscription-backed remote inference and usage-based remote inference.
- **Rationale:** Support informed model selection without exposing credentials or coupling clients to provider-native interfaces (SYS-FR-030–SYS-FR-043, SYS-FR-047).
- **Allocation:** Model registry, provider connection management and canonical interfaces.
- **Verification:** Discover supported models using different authorized provider connections, select a model and verify correct execution, capability validation and billing-route attribution. Verify invocation-specific selection does not implicitly change the user's persistent default preference. Demonstrate subscription-backed route behavior subject to its approved feasibility disposition.

#### SYS-FR-116 — Client-visible managed-memory browsing

- **Requirement:** Mimir MUST expose a bounded, provider-neutral, read-only interface for authenticated users to inspect their current managed memories. Clients MUST NOT require knowledge of the selected managed-memory provider's internal data representation.
- **Applicability:** User-owned managed-memory browsing.
- **Rationale:** Provide transparency into Mimir's defining functionality while preserving provider abstraction (D01-21, D01-25, SYS-FR-063, SYS-FR-066, SYS-FR-074, SYS-FR-076).
- **Allocation:** Managed-memory integration and canonical client interfaces.
- **Verification:** Browse owned memories using the canonical interface, including empty results, unavailable optional metadata and provider unavailability; verify owner isolation and absence of mutation capabilities.

#### SYS-FR-117 — Client-visible concurrency conflicts

- **Requirement:** Mimir MUST expose sufficient authoritative state and conflict information to allow clients to detect and recover from stale or conflicting resource operations without silently overwriting newer accepted changes.
- **Applicability:** Concurrent conversation updates, project reassignment, branching and inference submissions.
- **Rationale:** Support consistent interaction from multiple clients (SYS-FR-026–SYS-FR-027, SYS-FR-084, SYS-FR-087).
- **Allocation:** Conversation management, execution management and canonical interfaces.
- **Verification:** Submit competing operations using outdated resource state and verify that conflicts are distinguishable from validation failures and previously accepted idempotent replays. Verify a conflicting generation submission is not automatically resubmitted against newer conversation state after refreshing.

#### SYS-FR-118 — Client-accessible operation recovery

- **Requirement:** Mimir MUST expose the operation identities, acceptance information and recovery interfaces necessary for clients to recover previously submitted operations following ambiguous acknowledgement, disconnection or client termination.
- **Applicability:** Recoverable creation and inference operations.
- **Rationale:** Prevent duplicate resources, duplicate generation and unintended remote-provider charges (SYS-FR-027, SYS-FR-084–SYS-FR-085, SYS-FR-096–SYS-FR-097).
- **Allocation:** Execution management and canonical client interfaces.
- **Verification:** Interrupt client acknowledgement after successful backend acceptance and recover the original operation identity without retransmitting unavailable request content. Distinguish known acceptance, known expiry where evidence exists and unknown outcomes; unknown does not authorize automatic reexecution. Metadata-only client journal implementation is assigned to the future CLI SDD.

#### SYS-FR-119 — Client-accessible execution observation and control

- **Requirement:** Mimir MUST expose consistent execution observation and explicit cancellation capabilities for conversational and standalone inference. Client attachment, reattachment and inspection MUST NOT initiate a new generation operation.
- **Applicability:** Active and retained inference runs.
- **Rationale:** Support interactive streaming and recoverable one-shot inference through the same canonical execution architecture (SYS-FR-044–SYS-FR-045, SYS-FR-090–SYS-FR-096).
- **Allocation:** Execution management and communication interfaces.
- **Verification:** Observe a run from multiple authorized clients, disconnect and reconnect, retrieve its current result and request cancellation without creating duplicate generation. Verify observation and disconnection do not implicitly cancel execution.

#### SYS-FR-120 — Authoritative client-visible execution outcomes

- **Requirement:** Mimir MUST expose sufficient information for clients to distinguish authoritative execution completion, provisional output, cancellation requests, terminal failures, interrupted execution, unavailable information and degraded operation.
- **Applicability:** Inference execution, working-context degradation and managed-memory processing status.
- **Rationale:** Prevent clients from misrepresenting incomplete execution, unavailable memory or uncertain external outcomes as successful operation (SYS-FR-047, SYS-FR-061–SYS-FR-062, SYS-FR-080, SYS-FR-086, SYS-FR-091–SYS-FR-096).
- **Allocation:** Execution management, context management, managed-memory integration and canonical interfaces.
- **Verification:** Exercise successful, failed, cancelled, interrupted, ambiguous and degraded scenarios and verify that their externally observable outcomes are distinguishable. Verify usage not reported by a provider remains unknown rather than zero and quota exhaustion does not automatically switch billing routes.

#### SYS-FR-121 — Structured and actionable interface errors

- **Requirement:** Mimir MUST expose consistent, machine-interpretable errors with sufficient non-sensitive information for clients to distinguish relevant failure categories and determine whether recovery, reauthentication, correction or explicit resubmission is appropriate.
- **Applicability:** All canonical client-facing operations.
- **Rationale:** Enable interoperable and reliable clients without requiring interpretation of provider-specific error messages (SYS-FR-001, SYS-FR-040, SYS-FR-046, SYS-FR-061, SYS-FR-085, SYS-FR-088, SYS-FR-097).
- **Allocation:** Canonical interface, security enforcement and subsystem error normalization.
- **Verification:** Exercise authentication failures, inaccessible resources, invalid requests, concurrency conflicts, expired recovery evidence, unavailable dependencies, capacity limits and ambiguous provider outcomes. Verify errors do not disclose other users' resources, secret credentials, private memory contents or unnecessary provider-native diagnostics.

#### Reviewed behavioral policies and design boundaries

| Client-facing capability | Approved interpretation |
|---|---|
| Canonical interface | One backend-owned, provider-neutral contract for CLI, TUI and future web clients, independently versioned and verifiable. Only approved provider authorization interactions may use an external provider authentication service; no direct provider inference, memory internals or database access to bypass the backend. Loopback-only V1 ingress remains authoritative (D01-19, D01-22, SYS-FR-104–SYS-FR-106). |
| Authenticated account interaction | Inspect personal account and preferences, authenticate, renew/inspect/revoke sessions and manage passwords according to approved Section 2.1. Owner-scoped access and applicable session authorization must be enforced for protected resources and ongoing observation. Restricted administrative provisioning and disablement remain separate authorized maintenance concerns (SYS-FR-004–SYS-FR-013, SYS-FR-106–SYS-FR-107). |
| Projects | Create, inspect, modify, list and delete only empty owned projects. Project deletion cannot implicitly detach or delete conversations or memories (SYS-FR-014–SYS-FR-018, SYS-FR-107). |
| Conversations and canonical messages | Create, inspect, list, reassign, archive, restore and branch; retrieve complete visible history, submit user messages, support historical user-message editing through independent branching and explicit response regeneration. Preserve authoritative association, immutable history, ordering and concurrency semantics. No permanent conversation, message or dependent-branch deletion (SYS-FR-016–SYS-FR-029, SYS-FR-107–SYS-FR-110, D01-25). |
| Resource discovery and resumption | Bounded ordered resource retrieval, supported filters and continuation information. Provide deterministic recent-activity discovery of active accessible conversations and access to archived history when selected; expose any associated nonterminal run. The backend materializes exact visible branch history independent of context selection. Distinguish the mutable memory-browse consistency model from immutable message history. Exact ordering keys, continuation policy and resource limits remain downstream (SYS-FR-108–SYS-FR-110). |
| Request targeting | Clients explicitly resolve intended run type, conversation and applicable project context. Backend validates ownership, association, archive status and other acceptance constraints. Conflicting explicit conversation/project selection fails without reassignment. Project-associated persistent inference can use a composite or multiple coordinated recoverable operations; an explicitly selected standalone request may supply authorized project context but creates no conversation or memory ingestion obligation (SYS-FR-053, SYS-FR-111–SYS-FR-112). |
| Selection independence | Client navigation/selection does not create globally shared active resource state. No automatic server-side redirection to a different conversation based on another client's navigation, a recent conversation or a stale cached selection. Clearing selection does not delete, unassign or archive a resource. Client-specific sticky resolution and synchronization are deferred to the CLI SDD (SYS-FR-113). |
| Text input/output | Preserve intended text and instruction trust boundaries; return explicit validation failures for invalid/oversized input and do not silently truncate. Positional prompt, stdin-only prompt and prompt plus piped reference text are retained historical CLI interaction inputs; reference text remains user-level content. Exact representation, limits and CLI input/output conventions remain downstream (SYS-FR-114). |
| Model and provider connections | Expose approved owner-scoped establish, inspect, renew, replace, disable and remove connection operations; discover, inspect and explicitly select available authorized models, connection/billing categories and capabilities. Never expose secret credentials via metadata. Retain first-class local and explicitly authorized remote inference, with subscription-backed integration subject to approved feasibility. Invocation-specific selection does not silently change persistent defaults or trigger automatic provider fallback (SYS-FR-036–SYS-FR-043, SYS-FR-115). |
| Managed memory | Read-only owner-scoped browse of current records with bounded results and available metadata. Distinguish an empty result from unavailability. No client-managed extraction or ingestion controls, memory mutation, per-record deletion or account purge. Provider storage representation remains encapsulated (SYS-FR-076, SYS-FR-116, D01-25). |
| Conflicts and recovery | Expose authoritative concurrency state and distinguish conflicts from validation and accepted replay. No automatic resubmission against newer conversation state. Support metadata-only recovery of previously accepted operations with known/expired/unknown outcomes; never assume unknown proves nonacceptance. No recovery of lost prompt bodies through operation lookup or automatic new execution after ambiguous submission (SYS-FR-117–SYS-FR-118). |
| Observation and cancellation | Shared run inspection, attachment/reattachment, coherent snapshot/live updates and explicit cancellation for conversational and standalone inference. No durable replay of every token or new generation on attach. Observe independently of the initiating client (SYS-FR-090–SYS-FR-096, SYS-FR-119). |
| Outcomes | Distinguish transport disconnection from authoritative run outcome; cancellation requested from terminal cancellation; provisional checkpoints from completed canonical results; memory unavailability from successful empty retrieval; pending ingestion from completed inference; unknown provider-reported usage from zero; quota exhaustion from successful execution. Optional memory unavailability may permit explicit degradation under SYS-FR-061, but isolation failures remain fail-closed. No automatic billable fallback (SYS-FR-120). |
| Errors | Structured, stable, machine-interpretable error categories with non-sensitive actionable information and owner-isolation safeguards. Exact schemas, transport statuses and correlation/error catalog remain downstream (SYS-FR-121). |

#### Client design inputs and allocation boundaries

The historical CLI selection precedence remains a review input for the separate CLI SDD: explicit conversation; explicit project (create a conversation); sticky conversation; sticky project (create a conversation); otherwise standalone. An explicit standalone operation is independently supported by the backend, and this CLI policy is not a backend algorithm. A client must resolve a request and validate canonical associations rather than relying on a shared backend active selection. The original distinction between TUI browsing/navigation and shell sticky state, local-state scoping and atomic updates, metadata-only operation recovery journal (no prompt bodies or full responses), and confirmed final-result-only stdout for one-shot inference/attachment remain client-design inputs. Incremental provisional TUI display remains supported. Exact commands, flags, output streams, exit codes, key bindings, terminal UI, local persistence and recovery policies are not backend functional requirements.

| Concern | Authoritative design boundary |
|---|---|
| Required client-facing system capabilities | SAD Sections 1–2 |
| Communication architecture and compatibility strategy | SAD Section 6 |
| Exact operation semantics and backend implementation | Backend SDD |
| Exact request, response, error and event schemas | Canonical approved interface contracts |
| CLI command names/flags, sticky selection persistence and recovery journal | CLI SDD |
| Local credential storage | Client SDDs, subject to Section 8 security constraints |
| TUI navigation, rendering and themes | CLI/TUI SDD |
| Web interaction and presentation | Future web SDD |

Verify the backend independently through contract-conformant test clients or integration harnesses. Joint end-to-end client validation follows separate client implementation and does not gate completion of the backend SDD.

#### Historical technology and policy review inputs

The original shared contract is a reconciliation input, not authority to retain incompatible local-only or destructive-resource assumptions. The following technologies, limits and representation choices remain candidates for the assigned review, not newly finalized system requirements.

| Concern | Original candidate | Assigned review |
|---|---|---|
| Public interface protocol | REST and SSE | Section 6 |
| Machine-readable contract | OpenAPI 3.1 and SSE JSON schema | Section 6 |
| Independent interface version discovery | Lightweight non-sensitive metadata endpoint | Section 6 |
| Project/conversation pagination | Opaque cursor; 50 default, 200 maximum | Sections 6–7 and backend SDD |
| Message pagination | Opaque cursor; 100 default, 500 maximum | Sections 6–7 and backend SDD |
| Text content limit | 1 MiB UTF-8 | Section 6 and backend SDD |
| Session credential handling | Opaque bearer session | Section 8 |
| Client credential storage | OS keyring with protected-file fallback | CLI SDD |
| Client implementation | Go, Cobra and Bubble Tea | CLI SDD |
| Web client implementation | TypeScript, React and assistant-ui | Future web SDD |

#### V1 exclusions and downstream dependencies

Direct access to provider internals or databases by clients, LAN or public/externally hosted client ingress, web application implementation, collaborative/shared conversations, client-controlled memory ingestion or extraction, manual memory creation/editing/deletion, permanent conversation/account deletion, durable replay of every streaming event, automatic provider failover, client-owned authoritative conversation archives and agent harness/skill-management interfaces remain excluded from V1 (D01-19–D01-25). Provider-neutral extension boundaries do not authorize speculative client-specific server infrastructure.

| Concern | Assigned design boundary |
|---|---|
| Canonical versioned interface, discovery and compatibility, operation coverage and traceability, request/response and event schemas, typed errors | Section 6, backend SDD and approved contracts. |
| Owner authorization, ongoing stream access/revocation, provider authorization handoff, credential/secret handling and non-sensitive metadata | Section 8, backend SDD and relevant client SDDs. |
| Ordering, filtering, cursor/continuation semantics, exact canonical visible history retrieval, active-run discovery and concurrency state | Sections 6–7 and backend SDD. |
| Explicit run kind and target validation, project-associated creation/submission composition, text representations and limits, model/connection discovery and per-run selection | Sections 6–7, 9 and backend SDD. |
| Memory browsing, outcome/usage/degradation representation, external error normalization, execution recovery and coherent streaming/control contracts | Sections 6–9, 11 and backend SDD. |
| Operation/run recovery and temporary-state retention, supported full history export, cleanup and expiry | Section 2.8 and backend SDD; client export formatting and local recovery metadata retention in client SDDs. |
| CLI/TUI interaction policies, navigation/selection, local credentials/recovery journal, terminal rendering and future web client implementation | Separate future client SDDs; not part of backend implementation. |

Section 2.7 is complete at the functional-requirement level. Detailed communication architecture, contract replacement/reconciliation, security mechanisms, client implementation, backend implementation and verification remain pending.

### 2.8 Data lifecycle

**Status:** Owner-approved, 2026-12-22. All sixteen requirements SYS-FR-122–SYS-FR-137 and the proposed retention and restoration policies were approved without modification or additional considerations.

This section reconciles the original Mimir `docs/decisions/FINAL_V1.md`, `backend/DATABASE_DESIGN.md`, `backend/OPERATIONS.md`, and historical T21, T23, T35–T37 and T39 briefs with Sections 1 and 2.1–2.7. D01-25 supersedes historical permanent conversation deletion, individual memory deletion, account purge and associated deletion-fence replay. Retain ordinary operational cleanup, provider-managed correction and consolidation, coordinated on-demand backup, controlled restoration, authorization revalidation and safe execution recovery. Canonical data, provider-managed memory and operational data are distinct lifecycle classes, not requirements for separate physical stores.

#### SYS-FR-122 — Data lifecycle classification

- **Requirement:** Mimir MUST distinguish canonical persistent application data, provider-managed memory state and operational execution data. Each category MUST be governed by an explicit retention and maintenance policy consistent with its authoritative ownership and recovery obligations.
- **Applicability:** All information persisted by Mimir and its integrated providers.
- **Rationale:** Prevent temporary operational cleanup from becoming an unintended destructive user-data operation (D01-17, D01-25).
- **Allocation:** Data and information architecture, persistent-state management and provider integration.
- **Verification:** Classify persisted information and demonstrate that its retention and cleanup behavior follows the applicable lifecycle policy.

#### SYS-FR-123 — Durable canonical data retention

- **Requirement:** Mimir MUST preserve canonical persistent user information across ordinary service restarts, upgrades, reinstallation, conversation archiving and account disablement. Canonical conversation history and persistent user accounts MUST NOT be subject to automatic time-based expiration.
- **Applicability:** User accounts, projects, conversations, message history and their authoritative relationships.
- **Rationale:** Preserve durable personal information and the non-destructive lifecycle approved under D01-25 (SYS-FR-010, SYS-FR-020–SYS-FR-022, SYS-FR-029).
- **Allocation:** Canonical persistence and deployment lifecycle management.
- **Verification:** Perform restart, upgrade, archive/restore and disable/reactivate scenarios and verify that canonical user information remains intact. Verify that empty-project deletion remains permitted under SYS-FR-018 without implicit conversation or managed-memory deletion. Provider-internal correction and consolidation remain distinct from canonical archive retention.

#### SYS-FR-124 — Bounded standalone inference retention

- **Requirement:** Mimir MUST retain sufficient protected standalone inference state to support execution, inspection, cancellation and recovery within an explicitly bounded retention period. Expiration of standalone inference artifacts MUST NOT create canonical conversation history or memory-ingestion obligations.
- **Applicability:** Standalone inference inputs, provisional checkpoints, completed results and associated operational records.
- **Rationale:** Support recoverable one-shot inference without creating an indefinite secondary conversation archive (D01-18, SYS-FR-053, SYS-FR-082, SYS-FR-091–SYS-FR-093).
- **Allocation:** Execution management and operational-state lifecycle management.
- **Verification:** Recover a standalone run within its supported retention period and verify that expired artifacts become unavailable without introducing archive or ingestion records. Verify seven-day terminal result retention measured from the authoritative terminal outcome, minimal necessary input retention, protection of active/unresolved execution and distinct operation-identity retention.

#### SYS-FR-125 — Bounded execution and diagnostic retention

- **Requirement:** Mimir MUST apply explicit, bounded retention policies to operational execution artifacts and diagnostic information that are not required for canonical persistence or unresolved execution recovery.
- **Applicability:** Conversational execution checkpoints, resolved job details, diagnostic records, logs and transient execution metadata.
- **Rationale:** Prevent indefinite growth of operational data and unnecessary duplication of sensitive information (SYS-FR-047, SYS-FR-062, SYS-FR-091, SYS-FR-098).
- **Allocation:** Execution management, observability and operational maintenance.
- **Verification:** Exercise expiration of eligible operational artifacts and verify that canonical history, required provenance and recoverability remain unaffected. Verify ordinary diagnostics do not retain full assembled prompts, duplicated transcripts or memory contents.

#### SYS-FR-126 — Accepted-operation identity retention

- **Requirement:** Mimir MUST retain accepted-operation identities and their associated recovery evidence for an explicitly defined recovery period. Following expiration of the recoverable operation record, Mimir MUST retain sufficient bounded expiration evidence to distinguish known expired operations from unknown operations.
- **Applicability:** Recoverable project creation, conversation creation, branching and inference operations.
- **Rationale:** Prevent unintended duplicate operations and support reliable recovery following ambiguous acknowledgements (SYS-FR-027, SYS-FR-084–SYS-FR-085, SYS-FR-118).
- **Allocation:** Operation recovery and durable execution state.
- **Verification:** Exercise accepted-operation lookup during the approved 30-day recovery period from resolution, the following 30-day known-expiry evidence period, and after expiry-evidence cleanup. Verify that unresolved work retains necessary evidence, creation-only operations may resolve immediately at acceptance, inference ordinarily resolves at an authoritative terminal outcome, and unknown lookup does not imply nonacceptance. Expiration evidence is distinct from user-data deletion tombstones excluded by D01-25.

#### SYS-FR-127 — Unresolved execution evidence preservation

- **Requirement:** Mimir MUST preserve operational information required to reconcile unresolved inference operations and background execution obligations. Ordinary retention and cleanup mechanisms MUST NOT remove evidence necessary to determine whether an external operation was executed or safely resolved.
- **Applicability:** Ambiguous inference outcomes, unfinished jobs, unresolved managed-memory mutations and uncertain operation acceptance.
- **Rationale:** Prevent cleanup from causing duplicate provider execution, duplicate billing or inconsistent managed-memory processing (SYS-FR-070, SYS-FR-084–SYS-FR-085, SYS-FR-096–SYS-FR-100).
- **Allocation:** Execution management and operational-state persistence.
- **Verification:** Advance retention boundaries while an operation or memory mutation remains unresolved and verify that necessary recovery evidence is retained. Verify that unresolved obligations are not silently discarded and may remain held for authorized operator reconciliation.

#### SYS-FR-128 — Safe operational cleanup

- **Requirement:** Mimir MUST support controlled cleanup of eligible expired operational information without removing authoritative canonical user data, invalidating active execution or compromising unresolved recovery obligations.
- **Applicability:** Operational expiration, bounded maintenance and cleanup processes.
- **Rationale:** Maintain deployment stability and prevent unbounded storage growth while preserving the non-destructive data lifecycle (D01-24–D01-25, SYS-FR-124–SYS-FR-127).
- **Allocation:** Data lifecycle management, execution coordination and authorized maintenance.
- **Verification:** Exercise concurrent cleanup and execution, expired and nonexpired records, multiple ownership scopes and repeated maintenance operations. Verify canonical data, required provenance and active/unresolved recovery evidence are preserved. Exact scheduling, transaction boundaries, batch sizing and maintenance interfaces remain downstream.

#### SYS-FR-129 — Credential and authorization data lifecycle

- **Requirement:** Mimir MUST support lifecycle management of authentication and provider-authorization information independently of canonical user-data retention. Expired or revoked credentials MUST NOT regain authorization through ordinary retention, cleanup or subsequent use.
- **Applicability:** Mimir sessions, password credentials, provider connections and associated secret material.
- **Rationale:** Preserve secure access management without introducing permanent account deletion (D01-13, D01-25, SYS-FR-009–SYS-FR-013, SYS-FR-036–SYS-FR-037, SYS-FR-047).
- **Allocation:** Identity management, provider connection management and security enforcement.
- **Verification:** Expire and revoke sessions, replace credentials and remove authorized provider connections; verify invalidated credentials cannot authorize execution and required historical inference provenance remains intact without unnecessarily retaining obsolete credentials.

#### SYS-FR-130 — Coordinated on-demand backup

- **Requirement:** Mimir MUST support authorized, coordinated on-demand backup of the persistent information necessary to restore a functioning deployment, including canonical application data and the persistent state required by the selected managed-memory provider.
- **Applicability:** Deployment-authorized backup operations.
- **Rationale:** Protect durable personal information and managed memory against host failure, storage failure and deployment recovery (D01-10, D01-24–D01-25, SYS-FR-065, SYS-FR-081).
- **Allocation:** Deployment operations, persistence management and managed-memory integration.
- **Verification:** Produce a coordinated backup containing the required application and provider state and demonstrate that it is suitable for restoration. Verify manual offline/quiescent coordination, preservation of required execution and ingestion obligations, validation before reporting success and safe service resumption.

#### SYS-FR-131 — Backup completeness and integrity

- **Requirement:** Mimir MUST establish verifiable completeness, integrity and compatibility information for each supported coordinated backup. Incomplete, inconsistent or incompatible backup artifacts MUST NOT be represented as valid recoverable backups.
- **Applicability:** Application and managed-memory provider backup artifacts.
- **Rationale:** Prevent backup success from being reported when required recovery information is missing or inconsistent (SYS-FR-075, SYS-FR-081, SYS-FR-130).
- **Allocation:** Deployment maintenance and provider-specific backup integration.
- **Verification:** Exercise valid backups, missing components, corrupted artifacts and incompatible configuration or storage versions. Verify the recovery point, required components and relevant compatibility information, including applicable embedding configuration, are identifiable. Manifest and checksums are detailed design candidates.

#### SYS-FR-132 — Backup confidentiality and protection

- **Requirement:** Mimir MUST protect backup artifacts against unauthorized access and MUST support encrypted backup retention. Backup protection MUST NOT depend on exposing secret decryption material within the backup artifact itself.
- **Applicability:** Canonical application data, managed-memory state and protected operational information included in backups.
- **Rationale:** Backups may contain the complete private information of multiple users and therefore require protection comparable to the running deployment (SYS-FR-001, SYS-FR-066, SYS-FR-130).
- **Allocation:** Deployment security and backup management.
- **Verification:** Verify authorized backup creation and restoration, rejection of unauthorized decryption and failure when required recovery keys are unavailable. Encryption mechanisms, key management and treatment of sensitive provider credentials belong in Sections 8 and 11.

#### SYS-FR-133 — Controlled and validated restoration

- **Requirement:** Mimir MUST support an authorized restoration procedure that establishes a consistent application and managed-memory recovery point before the restored deployment is made available for ordinary use. Failed or incomplete restoration MUST NOT expose an inconsistent deployment as operational.
- **Applicability:** Host recovery, deployment replacement and restoration of a previous coordinated backup.
- **Rationale:** Preserve canonical history, memory recoverability, ownership boundaries and execution consistency (SYS-FR-020–SYS-FR-023, SYS-FR-065–SYS-FR-066, SYS-FR-081, SYS-FR-130–SYS-FR-132).
- **Allocation:** Deployment operations, persistence management and provider integration.
- **Verification:** Restore a representative backup into an isolated or quiescent deployment; validate canonical history, branch integrity, memory retrieval, required operational state and user isolation before enabling service. Verify explicit authorization for replacing existing state and truthful disclosure of the selected recovery point and possible loss of subsequent information.

#### SYS-FR-134 — Restored authorization integrity

- **Requirement:** Mimir MUST establish valid authentication and provider-authorization state before allowing a restored deployment to accept authenticated client activity or initiate provider execution. Restoration MUST NOT automatically reactivate stale sessions or rely on obsolete provider authorization.
- **Applicability:** Identity, session and provider-connection recovery from backup.
- **Rationale:** Prevent rollback of access-control state from unintentionally restoring previously revoked access (SYS-FR-009–SYS-FR-013, SYS-FR-037, SYS-FR-101–SYS-FR-102, SYS-FR-129).
- **Allocation:** Identity management, provider connection management, security and deployment recovery.
- **Verification:** Create a backup, subsequently revoke sessions or change account/provider authorization, and restore the earlier backup; verify that stale authorization does not automatically regain validity. Verify pre-restoration session invalidation, fresh authentication, administrator confirmation of restored account access status, fail-closed uncertain account/password state and revalidation or renewed authorization of restored provider connections before use.

#### SYS-FR-135 — Restored execution and ingestion consistency

- **Requirement:** Mimir MUST reconcile restored inference runs, accepted-operation records and managed-memory ingestion obligations before resuming execution. Restoration MUST NOT automatically replay external operations that may have executed after the selected backup recovery point.
- **Applicability:** Restored interactive runs, asynchronous background jobs and external provider operations.
- **Rationale:** Prevent duplicate inference, remote-provider charges and inconsistent memory mutations following restoration (SYS-FR-070, SYS-FR-085, SYS-FR-096–SYS-FR-100, SYS-FR-127, SYS-FR-133).
- **Allocation:** Execution management, managed-memory integration and deployment recovery.
- **Verification:** Restore a backup that predates the subsequent execution of an accepted inference run or memory-ingestion obligation; verify that potentially executed external work is not blindly replayed. Verify restored prior-pending state is not treated as proof of nondispatch after the recovery point; hold or safely reconcile ambiguous work, preserve relevant evidence and disclose possibly unavailable post-backup recovery information to clients. Unknown operation lookup does not authorize automatic resubmission.

#### SYS-FR-136 — Authorized data retrieval and export

- **Requirement:** Mimir MUST support authorized retrieval of its complete canonical conversation history and controlled enumeration of current provider-visible managed memories for the applicable inspection, export and maintenance capabilities.
- **Applicability:** User-owned conversation history, read-only memory browsing and deployment-authorized memory migration or maintenance.
- **Rationale:** Preserve data accessibility and portability without coupling clients to internal storage representations (SYS-FR-076, SYS-FR-081, SYS-FR-110, SYS-FR-116).
- **Allocation:** Canonical client interfaces, data management and managed-memory integration.
- **Verification:** Retrieve complete visible histories, including nested branches, and demonstrate complete controlled enumeration of current provider-visible memories or report explicit failure. Verify owner isolation, read-only user browsing and separate authorization of deployment maintenance; no public comprehensive account-export service or backend document-generation service is required.

#### SYS-FR-137 — Controlled persistent-state migration

- **Requirement:** Mimir MUST support controlled migration of persistent application and managed-memory state between supported deployment configurations, subject to validated compatibility and preservation of user ownership and authoritative information.
- **Applicability:** Supported host replacement, deployment transfer, storage upgrades and approved provider migration scenarios.
- **Rationale:** Support local-first deployment evolution and provider replaceability without tying durable personal information permanently to one hardware or software configuration (D01-10, D01-23–D01-24, SYS-FR-075, SYS-FR-081, SYS-FR-130–SYS-FR-136).
- **Allocation:** Deployment maintenance, data architecture and provider integration.
- **Verification:** Migrate a representative deployment to a supported target configuration and verify canonical history, memory recoverability, ownership isolation and required execution-recovery behavior. Validate specific source/target compatibility; no guarantee of universal provider interoperability, live migration or archive replay to reconstruct managed memory.

#### Approved V1 retention policies

The following functional retention boundaries were explicitly approved in Section 2.8 review (2026-12-22). Numerical periods in this table supersede the historical candidate status in Section 2.6; exact timestamp representation, scheduler cadence, eligibility checks, storage and contractual expiry responses remain downstream.

| Information | Approved retention policy |
|---|---|
| Persistent user accounts | No automatic expiration; disable/reactivate without destroying persistent information. |
| Projects | Retained unless an owned empty project is explicitly deleted under SYS-FR-018. |
| Canonical conversations, history and inherited branch references | No automatic expiration; archived history remains retained and authorized retrieval remains supported. |
| Provider-managed memory and required provider state | Durable provider-managed lifecycle; correction and consolidation remain provider-owned. No application-level time-based user-data deletion. |
| Standalone terminal results | Seven days from authoritative terminal outcome; protected input/checkpoints retained as necessary for execution and applicable recovery, without prematurely removing required active or unresolved evidence. |
| Resolved accepted-operation recovery identities | 30 days from resolution; creation-only operations may resolve at acceptance and inference ordinarily resolves at the authoritative terminal outcome. |
| Known-expired operation evidence | Additional 30 days after recovery identity expiry; retain only necessary minimal expiry evidence, not original prompts or results. Then ordinary lookup may be unknown. |
| Unresolved execution evidence and active execution state | Until safely resolved; retain information required to prevent unsafe replay or loss of durable obligations. |
| Other execution artifacts and diagnostic information | Bounded according to approved obligations; exact periods assigned to detailed design, preserving necessary provenance and recovery evidence. |
| Backup artifacts | Administrator-managed; no automated backup scheduling or retention orchestration in V1. |

Operation identity retention and standalone result retention are independent: an accepted-operation identity can remain recoverable after its temporary result expires. A known expired record does not reconstruct input or permit new execution. After expiry evidence ages out, unknown does not establish nonacceptance. No automatic recreation of a previously ambiguous operation is authorized. These operation expiry records are operational retention evidence, not deletion fences or account/conversation/memory tombstones.

Expiration of live operational data does not imply immediate removal of copies in existing administrator-managed backups. Restoration re-applies applicable operational expiration policies using the original retention clocks rather than restarting them. Protect required active and unresolved evidence consistent with SYS-FR-127 and SYS-FR-135.

#### Reviewed lifecycle and restoration policies

| Concern | Approved interpretation |
|---|---|
| Lifecycle authority | Canonical data is Mimir-owned; managed memory and its required persistent representation are provider-owned; temporary operational data is maintained according to purpose, recovery obligations and retention policy. Do not use cleanup to implement an excluded user-data purge. Provider-managed consolidation remains permitted (D01-17, D01-25, SYS-FR-122–SYS-FR-123). |
| Operational cleanup | Expire eligible resolved operational records through controlled authorized maintenance while preserving canonical relationships, necessary provenance and active or unresolved evidence. Automatic operational cleanup remains in scope, distinct from automated backup retention. No indefinite ordinary raw assembled-prompt, transcript or memory-content logging. Exact bounded periods and cleanup mechanism remain downstream (SYS-FR-124–SYS-FR-128). |
| Credential lifecycle | Revoke/expire sessions, replace passwords and remove provider connections without deleting canonical history or reactivating invalidated credentials. Preserve necessary non-secret historical connection identity for inference provenance without retaining obsolete credentials unnecessarily (SYS-FR-129). |
| Backup coordination | Manual on-demand offline/quiescent backup only: stop new mutations, safely settle or hold execution and ingestion; capture a consistent required application/provider recovery point including required operational obligations and compatibility metadata; validate completeness/integrity, protect encrypted artifacts and resume service as appropriate. Identify all required provider-owned persistent state, not only a vector index. No separate distributed snapshot coordinator (SYS-FR-130–SYS-FR-132). |
| Restore validation | Authorized isolated/quiescent restoration of one coordinated recovery point; validate data and branch integrity, provider compatibility, memory retrieval, ownership and required operational state before exposure. Explicit authorization is required when replacing existing state; disclose recovery point and potential loss of later data. Do not treat backup success as proof of a successful restore (SYS-FR-133). |
| Restored authorization | Invalidate pre-restoration Mimir sessions; require fresh authentication. Require administrator confirmation of restored account access status before admitting affected users; keep uncertain account state or password validity disabled until resolved. Revalidate or renew restored remote provider authorization before use. No independently maintained security-event journal is required solely for this policy (SYS-FR-134). |
| Restored execution | Distinguish ordinary restart using current durable evidence from restoration of older evidence. A job pending at the backup point might have run after it, so restored pending status alone cannot establish safe nondispatch. Reconcile or hold potentially executed work; no automatic remote generation or external mutation replay, no fabricated success and no silent provider substitution. Recover committed outcomes where available; communicate loss of post-recovery-point recovery evidence and preserve unknown-outcome safety. No independent replicated execution ledger required in V1 (SYS-FR-135). |
| Portability | Owner-authorized complete history retrieval supports client-formatted export; read-only current memory browse and separately authorized complete provider-visible enumeration support maintenance/migration. Validate supported application/provider/embedding migration paths before claiming compatibility; no universal memory interchange format, public full-account export, live migration or historical conversation replay merely to reconstruct memory (SYS-FR-136–SYS-FR-137). |

#### V1 backup, restoration and migration scope

Manual coordinated on-demand backup, encrypted backups, integrity/completeness/compatibility validation, controlled offline restoration, authorization revalidation, restored execution reconciliation and supported deployment migration are included. Automated backup scheduling and automated backup-retention orchestration, continuous backup, point-in-time recovery, multi-host replication, formal V1 RPO/RTO targets, permanent user-data purge and deletion-fence replay are deferred. Restore drills and integrity validation remain required; no enterprise disaster-recovery service or guaranteed recovery of changes after the selected backup point is implied.

#### Downstream design responsibilities

| Concern | Assigned design boundary |
|---|---|
| Data ownership/classification, persistent relationships, canonical versus operational records, expiry state, data portability and migration representations | Section 7 and backend SDD. |
| Authentication/session invalidation, account-status confirmation, provider credential revalidation and retention, backup security, encryption/key management and authorized maintenance | Section 8, Section 11 and backend SDD. |
| Standalone expiry enforcement, accepted-operation lookup and expiry semantics, recovery evidence, safe cleanup eligibility, scheduling and transaction boundaries | Sections 6–8, 11 and backend SDD. |
| Provider-specific backup, all required persistent state, embedding/other compatibility validation and supported storage/provider migration | Sections 7, 9–11, 13 and backend SDD. |
| Deployment storage and persistent volumes, preservation during restart, upgrade/reinstallation and removal of software | Sections 9–10, 11 and backend SDD. |
| Manual backup, manifest/checksum candidate, controlled restore and maintenance runbooks, recovery-point disclosure and execution reconciliation | Sections 8, 11, 13 and backend SDD. |
| Full canonical history export and read-only provider-neutral memory browsing, controlled complete maintenance enumeration | Sections 6–9 and backend SDD; export formatting in separate client SDDs. |
| Restore and migration acceptance, integrity/failure testing and verified compatibility | Sections 11 and 13 and backend SDD. |

Section 2.8 is complete at the functional-requirement level. Detailed data and security architecture, provider-specific feasibility, operational workflows, implementation and verification remain pending.

### 2.9 Administration

**Status:** Owner-approved, 2026-12-22. All eighteen requirements SYS-FR-138–SYS-FR-155 and their reviewed behavioral interpretations were approved without modification or additional considerations.

This section reconciles the original Mimir `backend/OPERATIONS.md`, `docs/decisions/FINAL_V1.md`, `DEPLOY-01` and historical T02, T03, T08 and T37–T41 briefs with Sections 1 and 2.1–2.8. Retain simple single-host self-hosted deployment, restricted local operator procedures, explicit validated configuration, first-class local inference and independently authorized remote inference, deployment-wide policy controls, privacy-preserving operational visibility and controlled maintenance/recovery. D01-25 supersedes historical account purge and deletion-fence operations. Historical implementation technologies and command names are review inputs, not independently authorized designs. The deployment administrator is a trusted infrastructure operator, not a central inference-provider account manager. Ordinary user resource authority remains distinct from deployment-administration authority.

#### SYS-FR-138 — Repeatable single-host installation

- **Requirement:** Mimir MUST support a repeatable installation procedure that establishes a functioning, self-contained deployment on a supported single-host environment, including the backend and its required infrastructure dependencies.
- **Applicability:** Initial deployment and installation on supported hosts.
- **Rationale:** Provide a practical self-hosted installation without requiring manual construction of each infrastructure component (D01-10, D01-19, D01-22, D01-24).
- **Allocation:** Deployment management and infrastructure provisioning.
- **Verification:** Perform a fresh installation using documented procedures and verify that required backend capabilities and dependencies are operational without a completed CLI or web client. Docker Compose is a historical candidate for Sections 9–10, not a newly finalized technology.

#### SYS-FR-139 — Deployment prerequisite and compatibility validation

- **Requirement:** Mimir MUST validate the applicable environmental, configuration and dependency prerequisites required for supported deployment operation. Missing or incompatible prerequisites MUST produce explicit, actionable outcomes.
- **Applicability:** Installation, startup, upgrades and deployment validation.
- **Rationale:** Prevent partially configured or incompatible installations from being represented as functioning deployments (D01-24, SYS-FR-040, SYS-FR-075).
- **Allocation:** Deployment validation and operational diagnostics.
- **Verification:** Exercise supported environments, missing dependencies, insufficient configuration, incompatible software versions and inaccessible required storage. Hardware capability detection is advisory; detection alone does not establish actual model-runtime hardware use.

#### SYS-FR-140 — Data-preserving installation lifecycle

- **Requirement:** Mimir MUST preserve canonical persistent application and managed-memory data during ordinary installation maintenance, reinstallation, software removal and supported deployment replacement procedures.
- **Applicability:** Installation lifecycle operations and persistent storage.
- **Rationale:** Prevent routine software administration from becoming an unintended destructive user-data operation (D01-25, SYS-FR-065, SYS-FR-123, SYS-FR-137).
- **Allocation:** Deployment management and persistent storage.
- **Verification:** Stop, reinstall and upgrade deployment components and verify persistent conversation history, accounts and managed-memory state remain intact. Verify software removal does not implicitly erase persistent data.

#### SYS-FR-141 — Controlled schema and dependency upgrades

- **Requirement:** Mimir MUST support controlled upgrades of its application, persistence schemas and required infrastructure dependencies. Upgrades MUST validate applicable compatibility requirements and MUST NOT silently perform incompatible or destructive state transitions.
- **Applicability:** Backend upgrades, database migrations and provider dependency upgrades.
- **Rationale:** Preserve durable information and reliable deployment evolution (D01-23–D01-25, SYS-FR-075, SYS-FR-123, SYS-FR-137).
- **Allocation:** Deployment lifecycle management, persistence management and provider integration.
- **Verification:** Exercise supported upgrades, incompatible migration states, failed upgrades and recovery procedures while validating preservation of persistent information. Database major-version upgrades and incompatible memory-provider migrations require explicit maintenance rather than silent startup behavior; forward-only Flyway migrations remain a detailed design and technology candidate.

#### SYS-FR-142 — Validated deployment configuration

- **Requirement:** Mimir MUST support explicitly defined and validated deployment configuration for its approved components and operational capabilities. Invalid configuration that prevents safe operation MUST NOT be silently ignored or replaced with incompatible defaults.
- **Applicability:** Backend, persistence, inference, memory, execution and deployment configuration.
- **Rationale:** Provide predictable operation and prevent ambiguous configuration behavior (D01-24, SYS-FR-040, SYS-FR-042, SYS-FR-075).
- **Allocation:** Component configuration and deployment management.
- **Verification:** Exercise valid configuration, missing required values, unsupported values and conflicting deployment settings. Distinguish deployment-wide settings, user preferences and per-execution selections and verify failure of invalid unsafe configuration.

#### SYS-FR-143 — Deployment secret management

- **Requirement:** Mimir MUST support secure provisioning and replacement of deployment-owned secrets independently of user-owned remote provider credentials. Deployment administration MUST NOT require embedding secret material in source code or ordinary diagnostic output.
- **Applicability:** Database credentials, service authentication, deployment encryption materials and related infrastructure secrets.
- **Rationale:** Preserve secure self-hosted operation and distinguish infrastructure access from personal inference authorization (D01-13, SYS-FR-037, SYS-FR-129, SYS-FR-132).
- **Allocation:** Deployment configuration and secrets management.
- **Verification:** Provision and replace deployment secrets and verify correct service operation without exposing secrets through configuration inspection, logs or ordinary diagnostics. No deployment-wide paid remote inference credential shared among users.

#### SYS-FR-144 — Local runtime and model provisioning

- **Requirement:** Mimir MUST support authorized provisioning and configuration of the local inference runtime and the model resources necessary for approved local model workloads. Model acquisition and significant model-resource changes MUST occur through explicit, controlled operations.
- **Applicability:** Local conversational generation, local memory generation and local embedding workloads.
- **Rationale:** Establish local inference as a first-class capability while accommodating different hardware capacities (D01-10, D01-14, D01-23–D01-24, SYS-FR-031–SYS-FR-032, SYS-FR-042, SYS-FR-071, SYS-FR-075).
- **Allocation:** Local runtime integration, model configuration and deployment administration.
- **Verification:** Provision supported local models, inspect their availability, exercise missing-model conditions and verify inference without requiring remote provider credentials. Verify model acquisition occurs through explicit authorized provisioning rather than unexpected downloads during message submission.

#### SYS-FR-145 — Deployment policy and workload configuration

- **Requirement:** Mimir MUST allow the deployment administrator to configure approved deployment-wide provider capabilities, local model availability, resource constraints and workload configuration policies. Deployment-wide restrictions MUST take precedence over conflicting user preferences and execution selections.
- **Applicability:** Local-only operation, supported provider integrations, workload configuration and resource policies.
- **Rationale:** Establish predictable deployment behavior while preserving independently owned user settings and credentials (D01-10, D01-13–D01-14, SYS-FR-032, SYS-FR-037, SYS-FR-039–SYS-FR-043, SYS-FR-088–SYS-FR-089, SYS-FR-102).
- **Allocation:** Deployment policy, inference configuration and execution management.
- **Verification:** Apply deployment restrictions and workload limits and verify that conflicting user selections are rejected without silent provider substitution. Verify deployment-wide local-only restriction applies to conversational, memory-generation and embedding workloads and cannot be bypassed through per-user or per-execution selection. Permitting a remote provider at deployment level does not authorize use of a user's credentials.

#### SYS-FR-146 — Administrative account lifecycle management

- **Requirement:** Mimir MUST provide authorized administrative operations necessary to provision user accounts, inspect applicable account-management information, perform administrator-assisted password recovery, and disable or reactivate accounts.
- **Applicability:** Deployment administration of Mimir user accounts.
- **Rationale:** Support foundational multi-user operation without public registration or enterprise identity-management infrastructure (D01-11, D01-20, D01-25, SYS-FR-003, SYS-FR-010–SYS-FR-011, SYS-FR-101).
- **Allocation:** Identity management and restricted administration interfaces.
- **Verification:** Provision multiple accounts, perform authorized password replacement, disable and reactivate accounts, and verify associated session and execution-control behavior. Verify absence of administrative permanent account deletion and account-data purge.

#### SYS-FR-147 — Restricted administrative access and interfaces

- **Requirement:** Mimir MUST restrict administrative capabilities to explicitly authorized operators. Ordinary authenticated users MUST NOT gain deployment-administration privileges merely through ownership of personal resources.
- **Applicability:** Administrative account operations, configuration, maintenance, backup, restoration and operational diagnostics.
- **Rationale:** Preserve the distinction between personal-resource authorization and deployment administration (D01-11, D01-13, SYS-FR-001, SYS-FR-003, SYS-FR-106).
- **Allocation:** Security architecture and administrative integration boundaries.
- **Verification:** Attempt administrative operations using ordinary user authorization and verify rejection; exercise supported operations using authorized operator access. Restricted application-level administration does not imply unrestricted access to other users' conversations, memories or provider credentials; the trusted host operator assumption remains distinct from application authorization.

#### SYS-FR-148 — Controlled service lifecycle

- **Requirement:** Mimir MUST support controlled startup, shutdown and restart of its deployment components while preserving durable state and applying the approved execution-recovery policies.
- **Applicability:** Ordinary service operation, maintenance and deployment restart.
- **Rationale:** Allow reliable operation without losing accepted work or corrupting persistent state (SYS-FR-096, SYS-FR-103, SYS-FR-123, SYS-FR-139–SYS-FR-142).
- **Allocation:** Deployment management and execution coordination.
- **Verification:** Start and restart a configured deployment, initiate controlled shutdown during active inference and memory processing, and verify recoverable execution outcomes. Validate required configuration and persistence compatibility before accepting work.

#### SYS-FR-149 — Service health and readiness reporting

- **Requirement:** Mimir MUST expose sufficient health and readiness information to distinguish a running process from a deployment capable of safely providing its applicable system capabilities.
- **Applicability:** Startup validation, operational status inspection and maintenance.
- **Rationale:** Prevent process availability from being mistaken for application readiness (SYS-FR-139, SYS-FR-141–SYS-FR-142, SYS-FR-148).
- **Allocation:** Operational health reporting and deployment management.
- **Verification:** Exercise successful startup, initialization failures, unavailable canonical persistence and incompatible schema conditions. Distinguish process liveness, safe core-service readiness and supporting dependency status.

#### SYS-FR-150 — Dependency health and degraded service reporting

- **Requirement:** Mimir MUST identify relevant dependency failures and expose their impact on supported system capabilities. Failure of an independently supporting dependency MUST NOT unnecessarily disable unaffected capabilities where safe continued operation is possible.
- **Applicability:** Canonical persistence, inference providers, managed-memory providers, model runtimes and background execution.
- **Rationale:** Preserve useful operation during partial dependency failures while making degradation explicit (SYS-FR-041, SYS-FR-061, SYS-FR-070, SYS-FR-080, SYS-FR-120).
- **Allocation:** Dependency integration, execution coordination and operational health reporting.
- **Verification:** Independently interrupt representative dependencies and verify correct capability availability, degradation reporting and recovery. Verify unavailable local/remote routes do not automatically redirect accepted requests; uncertain user isolation fails closed; eligible memory-ingestion obligations persist; ordinary health checks avoid potentially billable remote generation.

#### SYS-FR-151 — Privacy-preserving operational logging and correlation

- **Requirement:** Mimir MUST produce structured operational diagnostics with sufficient correlation information to investigate deployment, inference and background execution behavior without exposing unnecessary sensitive user information or secret material.
- **Applicability:** Backend components, provider integrations, execution coordination and deployment maintenance.
- **Rationale:** Support practical troubleshooting while preserving user privacy (SYS-FR-047, SYS-FR-062, SYS-FR-080, SYS-FR-125, SYS-FR-143).
- **Allocation:** Operational observability and security enforcement.
- **Verification:** Trace representative successful and failed operations across subsystem boundaries and inspect generated diagnostics for correlation and sensitive-data exposure. Ordinary logs exclude passwords, session credentials, API keys, complete prompts, conversation transcripts and managed-memory record contents.

#### SYS-FR-152 — Lightweight operational metrics and resource visibility

- **Requirement:** Mimir MUST expose sufficient bounded operational measurements to allow authorized operators to assess execution activity, resource contention, dependency behavior and background-processing progress.
- **Applicability:** Interactive inference, asynchronous memory processing and supporting deployment services.
- **Rationale:** Enable troubleshooting and capacity assessment on resource-constrained personal hardware (D01-24, SYS-FR-080, SYS-FR-088, SYS-FR-151).
- **Allocation:** Operational observability and resource management.
- **Verification:** Exercise varying workload conditions and verify meaningful measurements of execution activity, queue behavior, latency and failures without requiring a dedicated monitoring stack. Resource visibility is subject to applicable platform/runtime measurement capability; performance thresholds are established in Section 3 rather than implied by instrumentation.

#### SYS-FR-153 — Authorized maintenance and reconciliation

- **Requirement:** Mimir MUST provide restricted maintenance capabilities necessary to inspect unresolved operational conditions, perform eligible operational cleanup and safely reconcile execution or managed-memory processing failures.
- **Applicability:** Expired operational records, unresolved jobs, ambiguous external outcomes and operational maintenance.
- **Rationale:** Provide a controlled recovery path without permitting unsafe replay or direct modification of authoritative user data (D01-25, SYS-FR-070, SYS-FR-096–SYS-FR-100, SYS-FR-127–SYS-FR-128, SYS-FR-147).
- **Allocation:** Execution management, data lifecycle management and administrative interfaces.
- **Verification:** Inspect unresolved work, perform authorized maintenance and exercise safe reconciliation while verifying preservation of ownership and recovery evidence. Distinguish read-only inspection from state-changing operations; no general-purpose job editor, blind bulk retry, or destructive persistent user-data operation is authorized.

#### SYS-FR-154 — Administrative backup, restoration and migration

- **Requirement:** Mimir MUST provide authorized administrative procedures necessary to initiate coordinated backup, controlled restoration and supported persistent-state migration, with explicit reporting of completion, failure and required operator intervention.
- **Applicability:** Deployment backup, host recovery, storage migration and supported provider migration.
- **Rationale:** Make the data lifecycle guarantees established in Section 2.8 practically operable (SYS-FR-130–SYS-FR-137, SYS-FR-147).
- **Allocation:** Deployment administration and data lifecycle management.
- **Verification:** Perform an authorized backup and restoration drill and a supported migration scenario, exercising validation failures and required authorization revalidation. Preserve the approved manual/quiescent backup, encrypted artifact protection, controlled recovery point and safe execution reconciliation policies; no additional backup scope is authorized.

#### SYS-FR-155 — Operational documentation and recovery guidance

- **Requirement:** Mimir MUST provide sufficient maintained operational documentation for an authorized operator to install, configure, operate, diagnose, upgrade, back up, restore and recover a supported deployment without relying on undocumented implementation assumptions.
- **Applicability:** Supported installation, administration and maintenance workflows.
- **Rationale:** Make the system independently operable and reduce reliance on implementation-specific knowledge (D01-24, SYS-FR-138–SYS-FR-154).
- **Allocation:** Deployment documentation and operational runbooks.
- **Verification:** Execute documented installation, maintenance and recovery procedures against a representative deployment and verify completeness and consistency with supported behavior. Runbooks are verified implementation deliverables; instructions alone are not verification evidence.

#### Reviewed administrative policies and design boundaries

| Concern | Approved interpretation |
|---|---|
| Installation and prerequisites | Repeatable functioning single-host backend installation with required infrastructure, explicit validation of supported environment/dependencies, advisory hardware diagnostics and no separate completed client dependency. Preserve first-class local inference; do not equate detecting hardware with verified acceleration (SYS-FR-138–SYS-FR-139, D01-19, D01-24). |
| Data-preserving deployment lifecycle | Ordinary restart, upgrade, reinstall and software removal preserve persistent application and provider state. Validate supported schema and dependency compatibility; no silent incompatible migrations, storage-major-version updates or destructive reset. Incompatible upgrades require controlled maintenance and a supported recovery path (SYS-FR-140–SYS-FR-141, D01-25). |
| Configuration ownership | Explicit validated component-owned deployment configuration; incompatible unsafe configuration fails explicitly. Distinguish deployment settings, personal preferences and per-execution intent. Required local model workloads and provider integration configuration remain independently replaceable; no speculative dynamic configuration service (SYS-FR-142, SYS-FR-144–SYS-FR-145). |
| Secrets | Secure provisioning and replacement of deployment-owned infrastructure secrets, distinct from user-owned remote provider credentials. No shared administrator-funded remote inference account. No secrets in source code, ordinary logs or nonsecret configuration inspection (SYS-FR-143, D01-13). |
| Model provisioning | Authorize explicit acquisition and significant model-resource changes. Missing models diagnosed explicitly rather than silently downloaded as a side effect of message submission. A hybrid deployment need not provision a large local conversational model merely to use remote conversational generation; required local embeddings and other configured local workload resources remain necessary for their applicable capabilities. Fully local operation on suitable hardware remains required (D01-10, D01-14, SYS-FR-144). |
| Policy precedence | Deployment administrator configures supported provider integrations, local model availability, resource limits and deployment-wide restrictions. Individual users own remote connections and preferences, including personal local-only policy; individual requests specify selection. Deployment-wide and applicable owner restrictions take precedence; local-only covers all model workloads. A permitted remote route is not authorization to use a user's credential. No silent substitution or automatic billing-route failover (SYS-FR-032, SYS-FR-037, SYS-FR-041, SYS-FR-145). |
| Account administration | Authorized local operator can provision, inspect necessary administrative account metadata, perform administrator-assisted password recovery and disable/reactivate. Ordinary owner access does not confer administrator privileges. Trusted infrastructure operator is distinct from an ordinary Mimir user; restricted application-level administration does not grant unrestricted reading of other users' content or secrets. No public registration, enterprise RBAC, public general-purpose administrative API or account purge (SYS-FR-146–SYS-FR-147, D01-25). |
| Service lifecycle and health | Explicit safe startup/shutdown/restart preserving durable work and state. Distinguish process liveness, core readiness and restricted dependency diagnostics. Validate compatible canonical persistence and safe configuration before readiness; optional dependency failures do not by themselves imply total outage (SYS-FR-148–SYS-FR-150). |
| Partial dependency availability | Canonical persistence unavailable means core application not ready. Local runtime or remote provider outage disables affected routes but other explicitly chosen authorized routes may remain available when their required dependencies are available. Memory retrieval outage may permit explicitly degraded inference under SYS-FR-061; memory ingestion failure preserves durable obligations; unavailable embeddings affect applicable memory functionality. Isolation uncertainty fails closed. No automatic route switch or potentially billable remote generation solely for ordinary health checks; explicit provider interoperability tests require separate applicable authorization (SYS-FR-150). |
| Observability | Structured redacted operational metadata and correlated request/operation/run/job identities, outcome/failure classifications, context and memory-processing diagnostics. Bounded measurements such as active runs, queue/backlog depth, time to first token, generation duration, provider failures, ingestion failures and resource utilization where measurable. No ordinary raw prompt, transcript, memory contents or credential logging. No required monitoring stack; Section 3 establishes measurable quality criteria (SYS-FR-151–SYS-FR-152). |
| Maintenance | Authorized inspection, bounded eligible operational cleanup, conservative reconciliation of uncertain external outcomes, preservation of authoritative data and unresolved evidence. Separate read-only from state-changing procedures; no blind retry of all failed jobs or general-purpose administrative job mutation (SYS-FR-153, D01-25). |
| Backup/restore/migration | Expose authorized operator procedures for the approved Section 2.8 manual coordinated backup, encrypted backup protection, controlled restore/recovery point, restored authorization and execution revalidation and supported migration. Report failure and necessary intervention. No independent deletion-fence workflow or expanded backup scope (SYS-FR-154). |
| Documentation | Maintain and verify operational runbooks for installation, configuration, operation, diagnosis, upgrade, backup, restore and recovery (SYS-FR-155). |

#### Administrative operation coverage and technology review inputs

Provide restricted local operator commands and deployment configuration instead of a separate administrative application or general-purpose public administrative HTTP API. Commands below describe capabilities, not approved names, flags, transport or packaging choices.

| Operator capability | Required responsibility |
|---|---|
| Install | Establish the supported deployment and required infrastructure. |
| Start/stop/restart | Controlled service lifecycle with required state preservation and recovery. |
| Status | Inspect core readiness and relevant dependency availability. |
| Doctor | Read-only environment, compatibility and configuration diagnostics. |
| Logs | Inspect authorized structured, redacted operational diagnostics. |
| Account management | Provision, inspect applicable account information, disable/reactivate and assist password recovery. |
| Model management | Explicitly provision supported local model resources. |
| Maintenance | Inspect and safely reconcile operational conditions and perform eligible bounded cleanup. |
| Backup/restore | Authorized coordinated backup and validated restoration. |
| Upgrade/migration | Controlled supported deployment upgrade and state migration. |

Historical Docker Compose, local operator Makefile targets or deployment scripts/maintenance executable, Flyway forward-only SQL migrations, component-owned typed configuration, protected secret files/container secrets, structured logs and OpenTelemetry-compatible instrumentation remain review inputs. Hardware probes remain advisory and actual acceleration requires validation. No specific release pin, platform coverage, numerical measurement target, command name or administrative privilege implementation is finalized here.

#### V1 exclusions and downstream dependencies

Separate administrative web applications, general-purpose public administrative APIs, enterprise RBAC and identity-management infrastructure, central inference billing/provider-credential management, Kubernetes and distributed deployment coordination, automatic provider failover, advanced GPU scheduling, mandatory dedicated telemetry infrastructure, automated backup scheduling/retention orchestration, destructive permanent user-data deletion and purge workflows, and general-purpose background-job/workflow administration are excluded. Local operator maintenance and lightweight diagnostics remain in scope.

| Concern | Assigned design boundary |
|---|---|
| Operational performance, resource constraints, supported workloads and objectively verifiable scenario/measurement targets | Section 3. |
| Administrative authority and trust boundaries, account management, deployment versus user credential lifecycle, secret provisioning and restricted maintenance | Section 8 and backend SDD. |
| Persistence migration tooling, model/runtime provisioning, supported provider integration and instrumentation technology, version compatibility and lifecycle | Section 9 and backend SDD. |
| Supported environments, installation/topology, storage preservation, network isolation, hardware acceleration and resource/configuration strategy | Section 10 and deployment specifications. |
| Startup/shutdown, readiness, dependency failure/degradation, controlled upgrade, recovery, observability and authorized maintenance/runbooks | Section 11 and backend SDD/deployment specifications. |
| Backup/restore and migration procedures, administrative recovery controls and validation | Sections 7–9, 11, 13 and backend SDD. |
| Exact administrative commands, invocation authorization, configuration/secret representation and implementation mechanisms | Backend SDD and deployment specifications. |
| Verified installation, operational maintenance, restore, failure and upgrade acceptance evidence | Section 13 and implementation verification. |

Section 2.9 is complete at the functional-requirement level. Detailed technology selections, operational specifications, architecture, implementation and verification remain pending.

#### Section 2 closure

**Owner-approved functional baseline (2026-12-22):** All nine functional domains are finalized. The SAD owns the canonical assigned identifiers SYS-FR-001–SYS-FR-155. Of these, 150 are active V1 functional requirements and five are reserved/deferred under D01-25.

| Functional domain | Canonical identifier range | Active V1 | Deferred |
|---|---|---:|---:|
| 2.1 Identity and accounts | SYS-FR-001–SYS-FR-013 | 12 | 1 |
| 2.2 Conversation management | SYS-FR-014–SYS-FR-029 | 15 | 1 |
| 2.3 Model inference | SYS-FR-030–SYS-FR-047 | 18 | 0 |
| 2.4 Context management | SYS-FR-048–SYS-FR-062 | 15 | 0 |
| 2.5 Long-term memory | SYS-FR-063–SYS-FR-081 | 16 | 3 |
| 2.6 Execution management | SYS-FR-082–SYS-FR-103 | 22 | 0 |
| 2.7 Client interaction | SYS-FR-104–SYS-FR-121 | 18 | 0 |
| 2.8 Data lifecycle | SYS-FR-122–SYS-FR-137 | 16 | 0 |
| 2.9 Administration | SYS-FR-138–SYS-FR-155 | 18 | 0 |
| **Total** | **155 assigned** | **150** | **5** |

Deferred identifiers SYS-FR-012, SYS-FR-028, SYS-FR-077–SYS-FR-079 remain stable for traceability, carry no V1 acceptance/implementation obligations and MUST NOT be reused. D01-25 governs their exclusion and the associated non-destructive scope. Any subsequent new or changed functional requirement is subject to Section 0 change control. Section 2 approval establishes system-level functional authority, not finalized architecture, technology feasibility, component specifications, implementation or completed verification.

Proceed to Section 3 — Quality Attributes and Constraints, using the approved product and functional baseline. Use the separate SYS-QA and SYS-CON identifier categories and Section 0 quality scenario and significant requirement conventions; establish measurable or objectively verifiable quality obligations with explicit environments, required responses, allocation and verification. Historical targets are reconciliation inputs, not automatically approved thresholds. Subsequent architectural, technology, deployment, security, operational and traceability design remains necessary before overall Phase 1 owner approval.

## 3. Quality Attributes and Constraints

**Status:** Sections 3.1–3.13 approved; Section 3 complete at the requirements and architectural-driver policy level. Stage B performance baseline, reference resource profiles, measured supported scale, numerical resource/capacity budgets and final acceptance thresholds, recovery characterization, detailed operational policies, persistence/provider integrity design, security threat model, enforcement mechanisms and protection configuration, detailed maintainability/SRP realization and conformance verification, extension compatibility, migration and evolution mechanisms, detailed testability realization, test selection, invocation/evidence governance and efficiency characterization, detailed observability instrumentation, retention and verification, and supported deployment environments, runtime/hardware compatibility, packaging, installation, portability, upgrades and deployment verification, and architectural constraint realization and conformance evidence remain pending.

*Section responsibility (authoring guidance, not normative design):* Establish architecturally significant quality requirements and trade-offs, using scenarios and the requirement template in Section 0.

### 3.1 Performance and responsiveness

**Status:** Owner-approved quality requirements and benchmark/verification policy (2026-12-22); reference environment, measured baseline and final numerical acceptance thresholds pending validation and owner approval.

#### 3.1 scope and measurement authority

The intended V1 operating environment is a modest single-host installation, supporting both local and remote inference and asynchronous managed-memory processing. Mimir's performance obligations distinguish application overhead from the inherent performance of the selected model, runtime, hardware, remote service and network. Neither remote inference nor local inference is the prescribed universal performance baseline. Responsiveness MUST NOT be achieved by weakening user isolation, durable acceptance, canonical history integrity, execution coordination, context-selection rules or managed-memory consistency.

The original Mimir backend acceptance scenario PERF-01 is a reconciliation input for expected-user concurrency, first-output latency, scheduling delay, background-memory interference and streaming backpressure. Its requirement to determine release thresholds on selected hardware is retained. Historical CLI/TUI startup, rendering, input and cache targets belong to the future client SDD; they are not backend performance thresholds or authorization to implement a client in V1.

**Two-stage performance specification:**

- Stage A (this review): approve qualitative/observable performance requirements, representative workloads, measurement boundaries and initial engineering objectives. The numerical objectives below are design and investigation targets, not measurements, hardware-independent promises or finalized release gates.
- Stage B (before release acceptance): select the supported reference environment and pin representative workloads, dependencies and configuration; measure the baseline and establish owner-approved numerical acceptance thresholds. Section 13 MUST track outstanding environment, workload and threshold decisions and their verification evidence. Agents MUST NOT silently adjust approved thresholds or workloads to accommodate a failing implementation, nor mark unmeasured targets as satisfied. Preliminary findings that warrant revised requirements follow Section 0 change control.

#### 3.1 representative benchmark environments

| Environment | Representative conditions and stimulus | Purpose |
|---|---|---|
| A — Controlled interactive | Supported single-host deployment on a documented SSD-equipped reference workstation; real canonical persistence and authenticated loopback interface; deterministic simulated inference and managed-memory dependencies with recorded bounded delays; warmed application; one authenticated user, available execution capacity, representative 100-message conversation, fixed context budget and bounded memory results. | Measure application overhead, durable acceptance/finalization, context assembly, execution scheduling and streaming without uncontrolled model performance. |
| B — Controlled mixed workload | Same reference configuration; two distinct authenticated users with independent inference executions, active managed-memory ingestion, concurrent ordinary resource/status requests and multiple stream observers including a deliberately slow observer; deterministic dependency workloads and documented offered load. | Assess interference, queue behavior, independence, and streaming backpressure; not a declaration that two is the maximum or sufficient supported user count. |
| C — Large-history workload | Same controlled setup with a versioned fixture containing a conversation history of at least 10,000 visible messages, representative inherited/nested branch histories and active and archived conversations; bounded resource pages, context budget and memory results. | Verify that ordinary pages and bounded context assembly do not require unnecessary full-history materialization. Full history retrieval/export is measured separately. |
| D — Real inference characterization | Selected supported local and remote provider integrations exercised under documented models, workload, input/output size, context budgets, resource configuration and concurrency; distinguish cold and warm runtime conditions. Test local-only operation separately where relevant. Explicitly authorize credentials and any chargeable remote invocation. | Characterize end-to-end experience, local resource contention and provider-dependent latency rather than prescribing provider-independent model generation speed. |

These are reproducible scenario classes. Pin the actual reference host, available CPU/GPU and memory, operating system, storage, runtime and dependency versions, fixture sizes, workload configuration, network location and instrumentation at Stage B. Record configuration differences when comparing results. The simulated dependencies MUST be deterministic and representative of the applicable interface and relevant delay/failure behavior; passing a controlled benchmark does not prove real-provider performance or compatibility.

#### 3.1 measurement and verification policy

**Measurement boundaries.** Measure separately, where applicable, durable request acceptance, time waiting for execution eligibility/capacity, eligible-to-dispatch scheduling delay, working-context preparation (including separate managed-memory/dependency timing), provider dispatch to first available output, subsequent provider generation, normalized output delivery, and durable successful finalization. Measure asynchronous managed-memory processing independently from interactive completion. Report end-to-end first observable output and terminal completion as separate user-visible outcomes. Do not attribute a network/provider delay to application processing or count concurrent stages twice as sequential elapsed time. Use consistent monotonic elapsed-duration measurement at the relevant observation boundary and correlate stages without exposing prompt bodies, credentials or other sensitive content. Document timeouts, cancellations and errors separately from successful latency; report failures and sample count, p50, p95 and maximum for applicable latency distributions, without selectively discarding slow observations. For controlled representative operations, aim for at least 100 observations per condition where practical; justify smaller or separately bounded real-provider samples. Separate warm/cold and controlled/real results; report and compare equivalent workloads.

**Benchmark invocation and cadence.**

- Benchmark verification MUST be repository-owned, repeatable, independently executable and selectable by relevant scenario or group, using documented development/test commands and versioned fixtures. The benchmark harness is part of engineering verification, not a required end-user client feature.
- Routine implementation and pull-request verification MUST be capable of selecting affected controlled benchmarks and targeted regression tests rather than requiring the exhaustive benchmark suite on every task. Use a documented, traceable impact/risk selection policy; selected verification MUST cover the affected requirements and applicable cross-cutting invariants. Broader integration verification is required when risk or dependency impact warrants it, and at designated integration milestones; complete applicable system acceptance, regression and release performance evidence is required for release against the approved baseline. This policy does not authorize bypassing required repository checks, silently weakening verification or declaring unexecuted tests passed.
- Real local hardware and remote-provider characterization MUST be explicitly invoked in an appropriate environment, including for release evidence. Routine CI and developer tests MUST NOT silently use personal subscription capacity, incur provider charges, require unrelated credentials or depend on nondeterministic external inference for controlled benchmark success. An authorized real-provider run has an explicit bounded workload and recorded environment and usage/cost evidence when available.
- An operator MAY explicitly invoke a documented deployment performance characterization when establishing a local baseline or investigating a performance change after hardware, model, runtime or deployment configuration changes. It is not a mandatory benchmark during installation or service startup. Deployment prerequisite/compatibility validation and readiness checks remain distinct (SYS-FR-139, SYS-FR-149–SYS-FR-150).
- V1 MUST NOT introduce an automatically scheduled or continually running synthetic production benchmark process. Lightweight, privacy-preserving passive instrumentation of actual execution and resource operations supplies ongoing operational visibility (SYS-FR-151–SYS-FR-152); it is not a synthetic workload or substitute for reproducible controlled and release verification.

The exact testing tiers, selection and escalation rules, evidence reuse, agentic implementation workflow and CI strategy remain to be specified in Sections 3.9, 3.13 and 13 and the backend SDD/implementation governance. The intent is efficient verification without loss of architectural assurance. This section does not modify existing CI configuration or authorize a specific implementation.

#### SYS-QA-001 — Reproducible performance measurement and attribution

- **Requirement:** Mimir MUST support reproducible measurement of system performance under defined benchmark environments. Performance evidence MUST distinguish backend processing, execution queue delay, supporting dependency latency, model generation and output delivery. Performance verification MUST support independently executable, selectively applied benchmark scenarios in accordance with the benchmark invocation policy above.
- **Applicability:** Backend resource and execution operations, including applicable model and managed-memory integrations; development, release verification and explicitly invoked deployment characterization.
- **Rationale:** Establish reliable, actionable performance evidence that distinguishes application behavior from environmental and provider variability, without requiring continual synthetic production workloads or unnecessary benchmark execution on every implementation change.
- **Allocation:** Cross-system observability and instrumentation; benchmark infrastructure and system verification (SYS-FR-047, SYS-FR-062, SYS-FR-151–SYS-FR-152); backend SDD, deployment and Section 13.
- **Verification:** In environments A–D as applicable, submit representative resource requests and inference workloads with identifiable dependency delays. Correlate end-to-end and per-stage measurements, disclose differences and unsuccessful operations, reproduce controlled results under equivalent conditions and verify selective independent invocation. Verify that routine controlled runs do not require real-provider credentials or charges, and that ordinary deployment/startup does not launch synthetic benchmarking.

#### SYS-QA-002 — Resource retrieval responsiveness

- **Requirement:** Mimir MUST provide responsive retrieval of ordinary user-owned resource information independently of model-generation execution.
- **Applicability:** Authenticated account, project, conversation and execution detail and bounded discovery/page requests; excludes unbounded export and initial password verification as equivalent latency cases.
- **Rationale:** Keep ordinary interaction responsive even when generation is slow or ongoing.
- **Allocation:** Canonical client interface, authorization and persistence (SYS-FR-019, SYS-FR-093, SYS-FR-107–SYS-FR-109).
- **Verification:** In environment A, issue representative authenticated detail and bounded page requests using real canonical persistence. Initial engineering objective: p95 at most 150 ms from loopback request to response, including authorization and persistence, without a model-generation dependency. Characterize initial login/password verification separately without weakening secure password handling. Environment B exercises independence during active execution under SYS-QA-009.

#### SYS-QA-003 — Durable request acceptance responsiveness

- **Requirement:** Mimir MUST accept valid execution submissions and recover previously accepted identical operations promptly, without making acknowledgement dependent on completion of model inference or memory processing.
- **Applicability:** Valid conversational and standalone submissions and identical accepted-operation recovery with admissible capacity and normal canonical persistence.
- **Rationale:** Provide timely, authoritative acknowledgement without sacrificing atomic acceptance or idempotency.
- **Allocation:** Execution admission, operation identity, durable storage and canonical client interface (SYS-FR-083–SYS-FR-085, SYS-FR-118).
- **Verification:** In environment A, submit valid operations and replay matching accepted requests while deterministic model/memory processing is delayed. Measure acceptance and replay separately. Initial engineering objective: p95 at most 250 ms for each from authenticated request to acknowledgement. Confirm required durable commit precedes successful acknowledgement and no duplicate execution occurs.

#### SYS-QA-004 — Execution scheduling responsiveness

- **Requirement:** Mimir MUST initiate eligible accepted inference work promptly when the required execution capacity is available. Execution scheduling delay MUST be independently measurable from provider processing time.
- **Applicability:** Eligible accepted inference work in a ready service with required capacity available; queued work awaiting capacity or eligibility is separately observable.
- **Rationale:** Avoid idle scheduling delays and distinguish service scheduling overhead from model or dependency latency.
- **Allocation:** Execution coordination, admission and scheduling (SYS-FR-082, SYS-FR-087–SYS-FR-089).
- **Verification:** In environment A, accept eligible work with available capacity. Initial engineering objective: p95 at most 250 ms from availability of eligibility and capacity to execution start. Measure capacity/eligibility wait separately when present; verify no capacity limit or conversation exclusivity is bypassed.

#### SYS-QA-005 — Working-context preparation responsiveness

- **Requirement:** Mimir MUST assemble provider-ready working context with bounded processing overhead according to the approved context-selection and budgeting policies.
- **Applicability:** Representative conversational and standalone context configurations, including eligible managed-memory retrieval and the applicable instruction hierarchy.
- **Rationale:** Minimize avoidable pre-generation delay while preserving deterministic, authorized and model-aware context construction.
- **Allocation:** Working-context assembly, conversation retrieval, managed-memory integration and inference adapter boundary (SYS-FR-048–SYS-FR-062).
- **Verification:** In environment A, assemble a provider-ready context using fixed budgets, a representative history and bounded deterministic memory responses. Initial engineering objective: p95 at most 500 ms for controlled context preparation, with injected memory dependency delay documented. Attribute history retrieval, memory retrieval, selection/budgeting and serialization where applicable; real retrieval latency is separately characterized. Do not omit mandatory context or bypass selection policies to meet timing.

#### SYS-QA-006 — Incremental streaming delivery responsiveness

- **Requirement:** Mimir MUST forward available model-generated output promptly through its normalized streaming interface without unnecessarily buffering the complete response before delivery.
- **Applicability:** Active subscribed inference streams and normally consuming loopback observers; slow or disconnected observers are independently exercised under SYS-QA-009.
- **Rationale:** Preserve interactive streaming experience independently of overall model generation duration.
- **Allocation:** Provider inference adaptation, execution output coordination and canonical streaming interface (SYS-FR-044, SYS-FR-090–SYS-FR-094).
- **Verification:** In environment A, produce deterministic timed output incrementally and measure available output at the provider-adapter boundary to observation at the consuming loopback client. Initial engineering objective: p95 at most 100 ms incremental delivery overhead. Separate provider first-output time and subsequent generation from this measurement. Coalescing, if used, MUST preserve ordered content and responsiveness without violating checkpoint or lifecycle requirements.

#### SYS-QA-007 — Execution observation and cancellation responsiveness

- **Requirement:** Mimir MUST provide timely execution inspection, attachment, reattachment and cancellation acknowledgement independently of the duration of ongoing model generation.
- **Applicability:** Authorized operations against accepted and active executions and their retained observations.
- **Rationale:** Preserve client control and recoverable observation even during long-running inference.
- **Allocation:** Execution inspection, observation, cancellation and canonical interface (SYS-FR-045, SYS-FR-093–SYS-FR-095, SYS-FR-119).
- **Verification:** In environment A with ongoing deterministic provider generation, issue status, cancellation and observation attachment/reattachment requests. Initial engineering objectives: p95 at most 250 ms for status and authoritative cancellation acknowledgement, and at most 500 ms for a representative bounded attachment snapshot. Distinguish cancellation acknowledgement from actual provider cessation or terminal resolution; verify accepted lifecycle semantics.

#### SYS-QA-008 — Durable finalization responsiveness

- **Requirement:** Mimir MUST complete successful execution finalization promptly after the required successful provider outcome becomes available, without waiting for asynchronous managed-memory extraction or consolidation.
- **Applicability:** Successfully completed conversational and standalone inference with normal canonical persistence.
- **Rationale:** Make authoritative execution outcomes and committed history available promptly while keeping memory ingestion asynchronous.
- **Allocation:** Execution lifecycle, durable outcome persistence and establishment of eligible managed-memory obligations (SYS-FR-021, SYS-FR-068, SYS-FR-086, SYS-FR-092).
- **Verification:** In environment A, supply a successful provider outcome and delay subsequent memory processing. Initial engineering objective: p95 at most 250 ms from availability of the required provider outcome to authoritative durable successful finalization, including committed assistant content and atomically established eligible ingestion obligation where applicable. Verify that the delay does not postpone finalization and that durability and atomicity are preserved.

#### SYS-QA-009 — Interactive responsiveness during background processing

- **Requirement:** Mimir MUST preserve reasonable interactive responsiveness while performing asynchronous managed-memory processing and authorized operational maintenance. Background processing MUST NOT unnecessarily serialize or block independent interactive operations.
- **Applicability:** Concurrent independent user workloads, background memory processing, slow observers and compatible authorized maintenance; explicitly quiescent operations such as controlled restoration are not required to operate concurrently.
- **Rationale:** Prevent managed-memory and maintenance work from unduly blocking the assistant's interactive use; preserve independent execution and observation.
- **Allocation:** Workload coordination, execution admission, background processing, resource scheduling and streaming delivery (SYS-FR-068–SYS-FR-070, SYS-FR-087–SYS-FR-088, SYS-FR-098, SYS-FR-128).
- **Verification:** In environment B, run active memory processing alongside independent inference, ordinary authenticated reads/status and competing observers, including one deliberately slow consumer. Initial engineering objectives: p95 at most 300 ms ordinary representative resource/status responses and at most 200 ms incremental delivery to normally consuming observers. Compare with environment A; verify that a slow observer does not indefinitely block authoritative execution or independent observations. Exercise applicable compatible maintenance; characterize real hardware contention separately in D.

#### SYS-QA-010 — Bounded responsiveness under overload and dependency delay

- **Requirement:** Mimir MUST maintain explicitly bounded waiting behavior when a supporting dependency is slow or execution capacity is exhausted. Mimir MUST provide observable acceptance, rejection, degradation or authoritative failure outcomes according to the approved lifecycle policies.
- **Applicability:** Capacity exhaustion, constrained concurrency and delayed or unavailable dependencies; not a universal upper bound on completion of accepted remote or local model generation.
- **Rationale:** Avoid unbounded interactive blocking, ambiguous outcomes and unsafe retries during overload and partial dependency failure.
- **Allocation:** Admission and execution lifecycle management, dependency deadlines, context degradation, error normalization and operational visibility (SYS-FR-046, SYS-FR-061, SYS-FR-088, SYS-FR-097, SYS-FR-121, SYS-FR-150).
- **Verification:** In controlled A/B variants, exhaust configured capacity and inject dependency delays across the applicable configured deadline. Initial engineering objectives: p95 at most 250 ms for an admission rejection when rejection is the configured outcome and at most 250 ms additional handling following the injected deadline for the applicable observable response. Actual production limits/deadlines require later design approval; these targets do not authorize premature terminal outcomes, loss of accepted obligations, unsafe retry or implicit provider switching.

#### SYS-QA-011 — Performance with large conversation histories

- **Requirement:** Mimir MUST preserve bounded resource-retrieval and working-context processing behavior as canonical conversation histories grow, including histories containing inherited branch content.
- **Applicability:** Ordinary bounded pages and budgeted context construction for large canonical conversations, including inherited histories; full history retrieval/export necessarily has workload-dependent total cost.
- **Rationale:** Preserve practical responsiveness for a memory-oriented assistant retaining non-destructive canonical histories under D01-25.
- **Allocation:** Canonical history/branch persistence, resource discovery and retrieval, context selection and budgeting (SYS-FR-020, SYS-FR-051, SYS-FR-055, SYS-FR-108, SYS-FR-110).
- **Verification:** In environment C, exercise representative bounded pages at multiple history positions and inherited branches, and construct fixed-budget working contexts. Initial engineering objectives: p95 at most 500 ms for a representative bounded page and at most 750 ms for controlled context preparation. Compare with A, inspect resource behavior and verify avoidance of unnecessary full-history materialization for ordinary bounded operations. Preserve complete canonical history access and branch/instruction integrity; characterize full retrieval/export separately.

#### SYS-QA-012 — Local and remote inference performance characterization

- **Requirement:** Mimir MUST establish representative end-to-end performance measurements for its selected supported local and remote inference integrations under documented model, hardware, context and workload conditions. Real-provider benchmarks MUST follow the explicitly invoked, bounded and credential/usage-authorized benchmark policy above.
- **Applicability:** First-class local inference, fully local operation and selected supported remote integrations, including applicable subscription-backed and metered provider modes and independently configured memory workloads, subject to approved provider feasibility.
- **Rationale:** Establish realistic experience and resource expectations on selected deployments without assuming uniform provider speed, hardware capability or remote entitlement.
- **Allocation:** Provider-neutral inference and memory workload integrations, observability, deployment/resource characterization and system acceptance (SYS-FR-030–SYS-FR-035, SYS-FR-042, SYS-FR-047, SYS-FR-071, SYS-FR-152).
- **Verification:** In environment D, measure end-to-end first observable output and completion, distinguish queue/context and provider stages, record throughput where measurable and report input/output size and usage where available. Record selected model/version, quantization where applicable, runtime, workload, context, concurrency and relevant local/backend CPU, GPU and memory resource use; distinguish local cold model load from warm generation and concurrent background-memory interference. Remote characterization covers observable backend and network/provider boundaries, not unobservable remote compute resources. Explicitly bound remote calls and record usage/cost where available. Compare like configurations; do not set a universal TTFT or tokens-per-second threshold independent of the selected hardware/model/provider. Verify separately that controlled benchmarks and normal installation/startup do not invoke paid or subscription-backed inference to establish synthetic performance baselines.

#### 3.1 downstream decisions and closure

All twelve requirements SYS-QA-001–SYS-QA-012 are approved; the benchmark invocation and measurement policy is approved. Implementation and verification evidence are not yet established. In addition to the Stage B baseline decision, allocate these follow-up topics to the following sections:

| Concern | Assigned design boundary |
|---|---|
| Reference host/resource profile, supported workload and concurrency expectations, contention and numerical acceptance thresholds | Sections 3.2–3.3, 3.13, 9–10, 13. |
| Exact provider capability and local/remote feasibility, deadline and execution scheduling controls, passive timing instrumentation, diagnostic confidentiality | Sections 3.4, 3.6, 3.10, 5–6, 8–11 and backend SDD. |
| Repeatable benchmark suite and risk-based targeted/regression verification, independence of deterministic tests and authorized real-provider checks, explicit escalation to broader checks | Sections 3.9, 3.13, 13 and backend SDD/implementation governance. |
| Agentic development efficiency, including targeted task prompts and context acquisition, selective test execution, structured evidence and avoidance of repeated redundant verification | Sections 3.9, 3.13, 13 and backend SDD/implementation governance. |

**Owner-directed follow-up (development efficiency):** The initial Mimir implementation experienced lengthy local and CI verification cycles and considerable agent token consumption. The design process MUST revisit both engineering verification cost and agent token/context efficiency before authorizing implementation. Review task-to-component-to-requirement/test traceability; deterministic impact/risk-based test selection and escalation for shared contracts, schema, security and common execution changes; targeted task prompts and progressive document/context loading; concise structured test evidence with detail on demand; reuse of verified evidence for the exact applicable revision where independent review permits; and caching/avoidance of repeated redundant runs. Measure baseline wall-clock and CI duration, test invocations, review/retry cycles, available agent token usage and verification effectiveness (including escaped defects) before setting improvement targets. CI compute time is distinct from agent token usage; repeated agent retrieval, log analysis and retries can increase both elapsed time and token use. Detailed governance and acceptance rules remain pending separate owner review; performance benchmarking policy above does not authorize agents to skip mandatory checks or substitute unverified claims for evidence.

Proceed to Section 3.2 using SYS-QA-013 as the next unassigned quality identifier.

### 3.2 Resource efficiency

**Status:** Owner-approved (2026-12-22), SYS-QA-013–SYS-QA-025; numerical resource budgets and measured reference profiles remain pending technology and deployment design and baseline verification.

#### 3.2 scope and resource management strategy

Mimir's resource efficiency obligations apply to a modest single-host personal deployment, with local and remote inference as first-class capabilities (D01-10, D01-14, D01-24). The original Mimir architecture provides reconciliation inputs: independent model workload configuration, separate interactive and background worker coordination, bounded queues and stream buffers, short persistence transactions, conservative local inference concurrency, lightweight telemetry and actual verification of hardware acceleration. Its historical Ollama-only inference restriction is superseded. The original Qwen3-Embedding-4B configuration is a technology-selection input, not a newly approved resource or embedding-model decision.

Retain independent configuration of conversational generation, managed-memory generation and embedding generation (SYS-FR-042, SYS-FR-071, SYS-FR-075). Each may have different computational characteristics, capacity and latency needs. Conversational and managed-memory generation can use independent model selections and authorized provider connections; remote managed-memory generation remains subject to approved feasibility. Embeddings remain local in V1. The fully local mode MUST support all approved model workloads on suitable hardware without requiring a remote connection. Remote selection MUST NOT implicitly substitute the memory or embedding model or use another user's provider credentials.

Use validated deployment configuration, conservative workload concurrency, bounded admission and queues, runtime-supported resource management, controlled resource-exhaustion behavior and lightweight resource visibility. Mimir coordinates workload demand within the supported provider/runtime boundary; it does not become a general-purpose model-serving or hardware-scheduling platform. Model loading, unloading, placement, residency and runtime-internal memory management ordinarily belong to the selected inference runtime, subject to its verified capabilities. Preserve operator control of model-resource provisioning and deployment policy (SYS-FR-144–SYS-FR-145). Resource optimizations MUST NOT weaken canonical durability, isolation, memory-provider ownership, embedding compatibility, required working context or execution integrity.

#### 3.2 representative resource profiles

Use the following reference configurations in conjunction with the controlled and real-provider benchmark environments established in Section 3.1. These are verification scenarios, not separate product architectures, mandatory installation variants or claims of measured suitability on any particular hardware.

| Workload | Hybrid — local memory generation | Hybrid — remote memory generation | Fully local |
|---|---|---|---|
| Conversational generation | Remote | Remote | Local |
| Managed-memory generation | Local | Separately authorized remote, subject to feasibility | Local |
| Embedding generation | Local | Local | Local |
| Canonical conversation persistence | Local | Local | Local |
| Managed-memory persistence | Local | Local | Local |
| Relative local model-resource demand (qualitative, dependent on selected workloads and models) | Moderate | Relatively low | Highest |

A hybrid deployment need not provision a large local conversational model when conversational generation is remote. Required local supporting services, embeddings and any selected local memory-generation workload remain necessary for applicable functionality. The fully local profile is a production capability, not merely a diagnostic or test substitute. All profiles preserve the same canonical account, conversation and memory boundaries.

#### SYS-QA-013 — Reproducible resource consumption characterization

- **Requirement:** Mimir MUST support reproducible measurement of resource consumption under representative idle, interactive, background-processing and mixed-workload operating conditions.
- **Applicability:** Backend services, persistence infrastructure, managed-memory infrastructure and locally hosted inference runtimes.
- **Rationale:** Establish realistic hardware requirements and distinguish application resource consumption from model execution requirements.
- **Allocation:** Deployment architecture, operational observability and verification infrastructure (SYS-QA-001, SYS-QA-012, SYS-FR-139, SYS-FR-152).
- **Verification:** Under applicable Section 3.1 benchmark environments and Section 3.2 profiles, characterize CPU utilization, system memory, accelerator utilization and memory where measurable, persistent storage, storage I/O, network activity, active work and queue measurements. Distinguish application overhead from supporting infrastructure and local model workload consumption where observable; record environmental configuration and measurement limitations.

#### SYS-QA-014 — Economical baseline infrastructure footprint

- **Requirement:** Mimir MUST support deployment on a single personal computing host without requiring infrastructure unrelated to its approved V1 capabilities. A deployment relying on remote conversational generation MUST NOT require provisioning a large local conversational model merely to support core backend operation.
- **Applicability:** All supported V1 deployment configurations.
- **Rationale:** Maintain practical self-hosting requirements and avoid infrastructure complexity disproportionate to a personal application (D01-10, D01-14, D01-24).
- **Allocation:** System decomposition, technology architecture and deployment architecture (SYS-FR-138–SYS-FR-145).
- **Verification:** Deploy and exercise an approved hybrid configuration without provisioning a local conversational model or unnecessary distributed infrastructure. Verify required supporting services, local embeddings and selected memory workloads remain functional. Confirm no mandatory Kubernetes, distributed coordination or dedicated monitoring stack.

#### SYS-QA-015 — Workload-specific resource configuration

- **Requirement:** Mimir MUST support independently configurable resource and execution limits for conversational inference, managed-memory generation and embedding workloads, to the extent supported by their respective providers and runtimes.
- **Applicability:** Local and remote model workloads.
- **Rationale:** Different model workloads have different computational characteristics, latency expectations and usage costs.
- **Allocation:** Inference integration, managed-memory integration, execution management and deployment configuration (SYS-FR-040, SYS-FR-042, SYS-FR-071, SYS-FR-075, SYS-FR-088, SYS-FR-145).
- **Verification:** Configure different workload models, applicable context/output limits, concurrency and background processing capacity. Verify that changing conversational inference configuration does not implicitly modify memory-generation or embedding configuration. Exercise supported provider/runtime controls and verify unsupported controls are not represented as enforced. Do not require Mimir to implement unavailable provider-internal resource controls.

#### SYS-QA-016 — Bounded compute and memory resource consumption

- **Requirement:** Mimir MUST constrain application-controlled workload admission and execution concurrency according to approved deployment resource limits. Mimir MUST provide observable and controlled behavior when available computational resources are insufficient to accept or execute additional work.
- **Applicability:** CPU, system RAM, GPU and other supported accelerator resources.
- **Rationale:** Prevent avoidable resource exhaustion and uncontrolled contention on modest personal hardware.
- **Allocation:** Execution admission, workload coordination, deployment configuration and runtime integration (SYS-FR-088, SYS-FR-089, SYS-FR-145, SYS-QA-010).
- **Verification:** Exercise workloads under constrained configurations and capacity exhaustion. Verify queueing, rejection or controlled resolution as appropriate without losing accepted durable execution obligations or implicitly substituting providers. This does not assert the ability to predict or prevent every operating-system-level out-of-memory condition; verify applicable interruption/recovery behavior separately.

#### SYS-QA-017 — Efficient local model resource utilization

- **Requirement:** Mimir MUST utilize locally hosted model resources without unnecessary duplication of model instances or avoidable repeated model initialization. Model residency and loading behavior MUST respect the capabilities and configuration of the selected local inference runtime.
- **Applicability:** Locally hosted conversational, memory-generation and embedding models.
- **Rationale:** Local model loading and simultaneous model residency can consume substantial memory and introduce avoidable latency.
- **Allocation:** Local inference integration, runtime configuration and workload coordination (SYS-FR-031–SYS-FR-032, SYS-FR-042, SYS-FR-144, SYS-QA-012).
- **Verification:** Under representative supported hardware, characterize repeated inference, cold and warm model execution, concurrent model requests and model changes. Verify no unnecessary application-controlled duplicate instances or initialization; document runtime-owned loading, unloading, accelerator placement, residency and observable memory behavior.

#### SYS-QA-018 — Resource-bounded background processing

- **Requirement:** Mimir MUST constrain managed-memory ingestion and other background processing workloads such that they do not unnecessarily exhaust resources required for interactive operations. Background-work resource limits MUST NOT cause accepted durable processing obligations to be silently discarded.
- **Applicability:** Managed-memory extraction, consolidation and indexing, operational cleanup and other approved background processing.
- **Rationale:** Managed memory must remain reliable without making the interactive assistant unresponsive.
- **Allocation:** Background execution management and managed-memory integration (SYS-FR-068–SYS-FR-071, SYS-FR-080, SYS-FR-088, SYS-FR-098–SYS-FR-100, SYS-QA-009).
- **Verification:** Accumulate a representative ingestion backlog while executing interactive inference. Verify bounded active background processing, continued interactive responsiveness and preservation of unresolved obligations. A temporary durable backlog within available storage and approved admission policy is permissible; resource limits do not authorize discarding committed ingestion obligations, unsafe reconciliation or unbounded admission.

#### SYS-QA-019 — Bounded transient memory utilization

- **Requirement:** Mimir MUST apply explicitly bounded resource-management policies to application-controlled transient data structures, buffers, caches and intermediate processing state. Ordinary bounded operations MUST NOT require unnecessary materialization of complete canonical conversation histories or managed-memory collections.
- **Applicability:** Working-context assembly, streaming output, resource pagination, execution observation and temporary processing state.
- **Rationale:** Prevent application memory consumption from growing unnecessarily with retained history or the number of processed requests.
- **Allocation:** Data retrieval, context assembly, streaming, caching and execution-observation components (SYS-FR-051, SYS-FR-055–SYS-FR-058, SYS-FR-091, SYS-FR-094, SYS-FR-108, SYS-QA-006, SYS-QA-011).
- **Verification:** Exercise large histories and messages, concurrent streams, slow consumers and repeated requests. Verify transient resource consumption follows applicable configured bounds, unused transient state is released and authoritative history, necessary checkpoints and recoverable observation remain intact.

#### SYS-QA-020 — Bounded shared runtime resources

- **Requirement:** Mimir MUST manage connections and other shared runtime resources according to explicit capacity and lifecycle policies, preventing uncontrolled allocation or indefinite resource retention.
- **Applicability:** Database connections, provider connections, worker resources, event subscriptions and concurrent client requests.
- **Rationale:** Resource leaks and unbounded connection allocation degrade or destabilize even relatively small deployments.
- **Allocation:** Persistence integration, provider integration, execution management and canonical client interfaces (SYS-FR-088, SYS-FR-090, SYS-FR-094, SYS-FR-099, SYS-FR-103, SYS-QA-010).
- **Verification:** Exercise repeated requests, connection failures, stream disconnections, concurrent operations and dependency delays. Verify allocations remain bounded and resources are appropriately released or reused. Specify exact connection-pooling, timeout, subscription and lifecycle mechanisms in the backend SDD.

#### SYS-QA-021 — Efficient persistent data representation

- **Requirement:** Mimir MUST avoid unnecessary duplication of durable application data and independently managed canonical representations where such duplication is not required for integrity, recoverability, indexing or supported provider behavior.
- **Applicability:** Conversation history, conversation branches, execution records, managed-memory integration and operational diagnostics.
- **Rationale:** Reduce storage growth while preserving clear authoritative data ownership.
- **Allocation:** Data and information architecture, persistence design and managed-memory integration (SYS-FR-020–SYS-FR-021, SYS-FR-023–SYS-FR-025, SYS-FR-063–SYS-FR-065, SYS-FR-091, SYS-FR-123–SYS-FR-128).
- **Verification:** Exercise conversation branching, historical editing, regeneration, memory ingestion and execution finalization. Verify existing canonical information is not unnecessarily copied or maintained as competing sources of truth. Preserve inherited immutable message-revision references, provider ownership of managed memories, bounded execution artifacts and avoidance of routine complete assembled-prompt retention. Necessary redundancy for indexing, backups and recovery remains permitted.

#### SYS-QA-022 — Storage capacity and exhaustion management

- **Requirement:** Mimir MUST provide sufficient visibility into persistent storage consumption and MUST exhibit controlled behavior when available storage capacity becomes insufficient for applicable operations. Mimir MUST NOT automatically delete canonical conversation history or user-owned managed memories to recover storage capacity.
- **Applicability:** Canonical persistence, managed-memory persistence, execution recovery records, model storage, logs and backup operations.
- **Rationale:** The non-destructive V1 user-data lifecycle under D01-25 makes long-term storage growth an expected system characteristic.
- **Allocation:** Data lifecycle management, deployment architecture, operational observability and execution admission (SYS-FR-123–SYS-FR-128, SYS-FR-130–SYS-FR-135, SYS-FR-150, SYS-FR-152, SYS-QA-010).
- **Verification:** Exercise representative storage growth and safely simulated storage exhaustion in an isolated test environment. Verify observable capacity problems, rejection or controlled failure of operations that cannot be durably completed, preservation of existing canonical data and necessary unresolved evidence, cleanup restricted to eligible operational artifacts, and appropriate recovery after capacity is restored. Preserve required durable acceptance and finalization semantics and provider-managed consolidation. V1 does not guarantee bounded total persistent data growth while retaining canonical history and managed memories indefinitely; storage growth must instead be observable, manageable and reasonably efficient.

#### SYS-QA-023 — Efficient model token consumption

- **Requirement:** Mimir MUST avoid unnecessary model input and output token consumption while preserving the approved working-context assembly, instruction precedence and model-generation behavior. Mimir MUST NOT reduce token consumption by silently truncating mandatory context or altering authoritative conversation content.
- **Applicability:** Conversational inference and applicable managed-memory generation through local, subscription-backed and usage-based providers.
- **Rationale:** Efficient token consumption improves remote usage efficiency, local inference performance and effective context-window utilization.
- **Allocation:** Context management, inference integration and managed-memory integration within supported provider capabilities (SYS-FR-040, SYS-FR-042–SYS-FR-043, SYS-FR-047, SYS-FR-050–SYS-FR-062, SYS-FR-064, SYS-FR-071).
- **Verification:** Inspect representative model requests to verify suppression of unnecessary duplicate context, model-aware budgeting, bounded optional history and retrieved memory, preservation of mandatory context, appropriate generation limits and accurate usage measurements where exposed by the provider. No optimization authorizes hidden provider switching, billable retry, mandatory-content truncation or changes to provider-owned extraction/consolidation semantics.
- **Scope clarification:** This is runtime token consumption by use of Mimir. Agentic development token consumption and low-overhead engineering verification remain the distinct owner-directed follow-up in Section 3.1 for Sections 3.9, 3.13, 13 and backend SDD/implementation governance.

#### SYS-QA-024 — Efficient embedding generation and retrieval

- **Requirement:** Mimir MUST support efficient embedding generation and semantic memory retrieval while preserving the approved embedding-configuration consistency and managed-memory ownership requirements. Mimir MUST NOT introduce redundant application-managed embedding or indexing operations that duplicate responsibilities owned by the selected managed-memory provider.
- **Applicability:** Managed-memory ingestion, consolidation and semantic retrieval.
- **Rationale:** Embedding generation may remain a significant local computational and storage expense even when conversational inference is performed remotely.
- **Allocation:** Managed-memory integration, embedding runtime configuration and technology architecture (SYS-FR-063–SYS-FR-065, SYS-FR-071–SYS-FR-075).
- **Verification:** Characterize embedding resource consumption during ingestion and retrieval with a consistent approved configuration. Verify Mimir does not independently regenerate or persist redundant embeddings outside the managed-memory provider boundary. Preserve provider-owned extraction/indexing and applicable isolation and migration policies. Exact embedding model, dimensions, batching support and index configuration remain subject to Section 9 review and feasibility.

#### SYS-QA-025 — Lightweight idle operation and operational overhead

- **Requirement:** Mimir MUST maintain a reasonably small incremental resource footprint during periods of inactivity. Routine health monitoring, operational instrumentation and background coordination MUST NOT introduce disproportionate continuous computational or storage overhead.
- **Applicability:** Running but substantially idle V1 deployments.
- **Rationale:** A personal assistant should remain available without continuously consuming significant computing resources when unused.
- **Allocation:** Backend lifecycle, operational observability, background execution and deployment configuration (SYS-FR-148–SYS-FR-152, SYS-QA-001).
- **Verification:** Over a defined idle interval on a representative deployment, observe CPU utilization, memory consumption, storage activity and external requests. Verify absence of unnecessary ongoing model operations, excessive polling, unbounded diagnostic growth and synthetic performance workloads. Legitimate pending background work and runtime-managed model residency are not an assumption of zero idle consumption.

#### 3.2 verification and quantitative resource budgets

Extend the Section 3.1 methodology and gather applicable resource measurements during the same representative performance benchmark runs where practical, rather than duplicating workloads in an independent exhaustive suite. Preserve selective invocation, explicit real-provider authorization and release evidence policy.

| Scenario | Primary resource measurements |
|---|---|
| Idle deployment | Baseline CPU, RAM and storage activity. |
| Remote inference | Application and supporting-service overhead, network activity, input/output usage where available. |
| Local inference | CPU/accelerator utilization, CPU/accelerator memory, model residency, warm/cold loading. |
| Managed-memory ingestion | Incremental compute demand, storage growth, queue depth/age and resource contention. |
| Mixed interactive workload | Contention, active execution capacity, transient resource consumption and responsiveness. |
| Large conversation histories | Transient memory consumption, storage I/O and retrieval behavior. |
| Resource exhaustion | Admission and observable failure behavior, durability and recovery. |

The approved resource obligations do not establish universal numerical CPU, RAM, accelerator memory or storage targets. Do not infer hardware requirements from historical model selections or the owner's current hardware. Establish reference hardware, verified acceleration and selected model/provider/runtime and persistence configurations, supported concurrent workloads, idle and mixed-workload measurement intervals, and resource budgets during later technology, deployment and verification design. Distinguish application overhead, supporting infrastructure footprint and model workload consumption where observable; record measurement scope, host/runtime limits, workload and configuration. Measure representative baselines before owner approval of numerical resource acceptance criteria. Unsupported or unobservable metrics MUST be identified, not fabricated. No requirement is proven by the approval of this subsection.

#### 3.2 exclusions and downstream decisions

Advanced GPU scheduling, distributed model execution, automatic hardware-driven provider switching, Mimir-owned dynamic model quantization, automatic model selection based on available resources, sophisticated per-user compute quotas and accounting, automatic destructive storage reclamation, mandatory resource-monitoring infrastructure, predictive hardware capacity management and automated infrastructure scaling remain excluded from V1. Configuring supported models and bounded workload limits, observing resource pressure, preserving accepted obligations and authorized operational cleanup remain in scope.

| Concern | Assigned design boundary |
|---|---|
| Supported account and execution scale, concurrency limits, workload coordination and admission/queue policy | Sections 3.3–3.4, 3.13, 5–6, 9–11 and backend SDD. |
| Efficient canonical storage, branch references, provider ownership, growth management, storage pressure and recovery | Sections 3.5, 7, 9–11 and backend SDD. |
| Local runtime, model residency and hardware acceleration, embedding model/dimensions, compatibility, independent workload configuration | Sections 9–10 and backend SDD. |
| Resource instrumentation, idle overhead and privacy, supported reference profiles and numerical resource budgets | Sections 3.10, 3.13, 9–11, 13 and deployment specifications. |
| Selective combined resource/performance evidence, hardware/provider feasibility, resource-exhaustion and lifecycle verification | Sections 3.9, 13 and backend SDD/implementation governance. |

All thirteen requirements SYS-QA-013–SYS-QA-025 are approved with no additional owner considerations. Implementation evidence, exact technology selections, supported reference resource profiles and numerical resource thresholds remain pending. Section 3.1's approved measurement, benchmark cadence and development-efficiency follow-up policies remain authoritative.

Proceed to Section 3.3 — Scalability and concurrency, using SYS-QA-026 as the next unassigned quality identifier.

### 3.3 Scalability and concurrency

**Status:** Owner-approved (2026-12-22), SYS-QA-026–SYS-QA-039. Representative controlled verification workload approved; measured supported capacities, exact workload limits, queue sizes, worker counts and technology-specific mechanisms remain pending.

#### 3.3 scope and architectural strategy

V1 targets a personal, single-host, loopback-only deployment with foundational multi-user isolation, first-class local and remote inference, and asynchronous managed-memory processing (D01-10–D01-11, D01-13–D01-14, D01-22–D01-25). Scalability is an architectural property, not authorization to implement distributed infrastructure or public remote access. Future family/cloud hosting and multi-instance execution remain evolution considerations under Sections 9 and 12.

Target vertical scalability on suitable hardware while preserving boundaries that accommodate later horizontal scalability. The original Mimir design supplies reconciliation inputs: optimistic conversation concurrency control, one nonterminal generation per conversation, independently executable conversations, per-owner serialized memory mutation, separate interactive/background coordination, bounded subscriber buffers, short persistence transactions, configurable capacities, and a durable queue with exclusive claims/leases. The historical single backend process with logical worker pools and PostgreSQL-backed queue are candidates for downstream architecture/technology selection, not newly prescribed mechanisms. No external message broker or advanced GPU scheduler is required.

Local and remote providers have different capacity characteristics. Preserve independently configured conversational, memory-generation and embedding workloads. Local workloads may compete for shared accelerator/host resources; remote connections may have separate authorization and provider-imposed limits. Do not conflate registered users, active clients, database connections and active inference operations. Preserve D01-25 non-destructive canonical retention and the execution/durability boundaries already approved in Section 2.

#### 3.3 representative operating scale

Use these small household-scale workload dimensions with Section 3.1 benchmark environments and Section 3.2 resource profiles. Establish repeatable controlled cases and measure corresponding real-provider capacity separately. These are representative verification workloads, not hard product caps, hardware-independent promises or authorization for household network access in V1.

| Dimension | Reference verification workload |
|---|---|
| Provisioned accounts | Five distinct accounts. |
| Simultaneously interacting users | At least two. |
| Concurrent authenticated clients | At least three, including two belonging to the same user. |
| Independent inference operations | Two concurrent runs with sufficient configured capacity in the controlled environment. |
| Constrained local inference | Exercise a single available execution slot; characterize actual local model concurrency on selected hardware. |
| Concurrent memory processing | Multiple owner-specific ingestion obligations and competing owner workloads. |
| Large conversation history | At least 10,000 visible messages per applicable large-history scenario, consistent with environment C. |
| Concurrent execution observers | Multiple authorized observers including a deliberately slow consumer. |

Measure throughput, queue delay, processing/terminal outcomes, failures, and resource consumption in representative idle, normal, mixed and overloaded conditions. Record workload definitions, configured limits, reference environment and provider characteristics. Establish final supported scale, real-provider expectations and numerical acceptance criteria through Section 3.1 Stage B; do not assume five accounts is the maximum or that two local model executions are feasible on every host.

#### 3.3 concurrency boundaries

| Scope | Required behavior or permitted concurrency |
|---|---|
| Same conversation | At most one nonterminal generation, including queued work; preserve accepted-operation recovery and conflict semantics. |
| Different conversations belonging to the same user | Concurrent execution permitted within applicable capacity and authorization. |
| Conversations belonging to different users | Concurrent execution permitted within applicable capacity and authorization. |
| Standalone inference | Independent execution permitted subject to approved capacity and lifecycle policies. |
| Memory mutations for one owner | Serialize mutations in approved order; safely hold conflicting later work during unresolved ambiguity. |
| Memory mutations for different owners | Concurrent processing permitted; avoid unnecessary global serialization. |
| Multiple clients observing one execution | Independent bounded observation; no additional generation or implicit cancellation. |
| Independent resource reads | Permitted during inference and background work; preserve authorization, canonical consistency and compatible maintenance restrictions. |

Distinguish application-controlled capacity from external service/runtime constraints. Coordinate independent eligible work without requiring strict equal allocation or an advanced priority scheduler. Provider exhaustion, missing authorization, a blocked owner mutation or a slow observer MUST NOT introduce unnecessary global serialization, unauthorized substitution or unsafe retry. Shared dependency exhaustion or unavailable capacity can legitimately constrain multiple workloads. Preserve durable accepted inference and eligible memory obligations; size/admit new work with awareness of downstream processing and storage capacity. No finite pending-work limit authorizes discarding unresolved durable evidence or violating successful-finalization obligations.

#### SYS-QA-026 — Defined operating scale and capacity characterization

- **Requirement:** Mimir MUST establish and document representative supported deployment workloads and characterize its behavior as concurrent user activity, inference execution, background processing and retained data volumes increase.
- **Applicability:** Supported single-host deployment configurations.
- **Rationale:** Establish realistic scalability expectations without arbitrary or hardware-independent capacity assumptions.
- **Allocation:** Deployment architecture, execution management, operational observability and system verification (SYS-FR-088, SYS-FR-139, SYS-FR-152, SYS-QA-001, SYS-QA-013).
- **Verification:** Exercise the representative V1 operating scenarios in Section 3.3, measuring throughput, queue delay, resource consumption, completion rates and failure behavior under normal and overloaded workloads. Final supported capacity MUST be derived from an approved reference environment and measured workload characteristics; distinguish controlled and real-provider results.

#### SYS-QA-027 — Single-host vertical scalability

- **Requirement:** Mimir MUST support increased workload capacity through supported changes to single-host computational resources, storage capacity and deployment configuration without requiring fundamental changes to its canonical system boundaries.
- **Applicability:** CPU, RAM, accelerator resources, persistence capacity and applicable workload configuration.
- **Rationale:** Allow deployments to evolve from modest personal workstations to more capable dedicated hosts within approved V1 deployment scope.
- **Allocation:** Technology architecture, deployment architecture and workload configuration (SYS-FR-030–SYS-FR-033, SYS-FR-138–SYS-FR-145, SYS-QA-014–SYS-QA-016).
- **Verification:** Characterize equivalent workloads under different supported resource configurations and verify applicable capacities can increase through validated configuration. This requirement does not guarantee linear performance improvement as hardware resources increase.

#### SYS-QA-028 — Concurrent user and client interaction

- **Requirement:** Mimir MUST support concurrent authenticated interaction by multiple distinct users and multiple clients belonging to the same user without unnecessary serialization, interference with independent client state or violation of ownership boundaries.
- **Applicability:** Account management, resource discovery, conversation interaction and execution observation.
- **Rationale:** Preserve foundational multi-user support and allow concurrent interaction through future clients.
- **Allocation:** Identity management, canonical client interfaces and backend resource management (SYS-FR-001, SYS-FR-008, SYS-FR-026, SYS-FR-106, SYS-FR-113).
- **Verification:** Exercise multiple authenticated users and concurrent clients, including multiple clients sharing an authorized session where applicable. Verify independent resource selection, authorization, session behavior and concurrent use without cross-user data or credential leakage.

#### SYS-QA-029 — Independent inference concurrency

- **Requirement:** Mimir MUST permit concurrent execution of independent conversational and standalone inference operations when the required provider and deployment capacity is available. Independent inference operations MUST NOT be unnecessarily serialized behind unrelated operations.
- **Applicability:** Local inference, remote inference, conversational inference and standalone inference.
- **Rationale:** Avoid imposing a global single-generation restriction merely because one local runtime or deployment has limited capacity.
- **Allocation:** Execution coordination and inference integration (SYS-FR-030–SYS-FR-033, SYS-FR-082, SYS-FR-087–SYS-FR-088, SYS-QA-016).
- **Verification:** Exercise deterministic providers configured for concurrent execution and representative independent conversations owned by the same and different users, standalone runs and concurrent local/remote paths. Verify eligible independent operations progress and applicable capacity, owner authorization and same-conversation exclusivity remain enforced. Characterize real-provider concurrency separately.

#### SYS-QA-030 — Contention-safe concurrent resource operations

- **Requirement:** Mimir MUST preserve authoritative resource and execution consistency when concurrent operations contend for the same mutable resource or execution identity. Conflicting operations MUST be resolved according to the approved concurrency, idempotency and execution lifecycle policies.
- **Applicability:** Conversation modifications, inference acceptance, branching, account/session operations and execution lifecycle transitions.
- **Rationale:** Increased concurrency MUST NOT introduce duplicate operations, stale overwrites or contradictory authoritative outcomes.
- **Allocation:** Domain management, persistence and execution coordination (SYS-FR-008, SYS-FR-026–SYS-FR-027, SYS-FR-083–SYS-FR-087, SYS-FR-095, SYS-FR-099, SYS-FR-117).
- **Verification:** Exercise concurrent conflicting submissions, identical retransmissions, stale modifications, simultaneous execution claims and cancellation/completion races using the real applicable persistence boundary. Verify same-conversation exclusivity including queued work, replay without new work, no stale overwrite, and no competing authoritative outcomes.

#### SYS-QA-031 — Layered workload capacity constraints

- **Requirement:** Mimir MUST enforce applicable concurrency and workload capacity constraints across deployment-wide, workload-specific and provider/runtime-specific execution boundaries. Provider-specific capacity restrictions MUST NOT result in unauthorized credential substitution or implicit provider switching.
- **Applicability:** Interactive inference, managed-memory workloads, embedding workloads and their supporting provider connections.
- **Rationale:** Local and remote execution workloads have different shared-resource, authorization and capacity constraints.
- **Allocation:** Execution admission, inference integration, managed-memory integration and deployment configuration (SYS-FR-037, SYS-FR-041–SYS-FR-042, SYS-FR-071, SYS-FR-088–SYS-FR-089, SYS-FR-102, SYS-FR-145, SYS-QA-015–SYS-QA-016).
- **Verification:** Configure representative aggregate and workload-specific execution limits; exercise simultaneous local/remote workloads, shared local runtime contention, simulated provider throttling and resource exhaustion. Verify applicable shared limits, owner-authorized binding and continued unrelated eligible activity where capacity permits. No sophisticated real-time quota prediction or GPU scheduler is required; respect known/configured capacity and observable provider limit responses.

#### SYS-QA-032 — Bounded overload admission

- **Requirement:** Mimir MUST enforce explicitly bounded admission and pending-work policies when offered execution demand exceeds available processing capacity. Work that cannot be accepted MUST receive an observable rejection or other authoritative nonacceptance outcome without creating partial accepted-operation state.
- **Applicability:** Inference submissions and applicable background-work admission boundaries.
- **Rationale:** Prevent overload from creating indefinitely growing queues or ambiguous execution state.
- **Allocation:** Execution admission, operation acceptance, persistence and canonical client interfaces (SYS-FR-083–SYS-FR-085, SYS-FR-088, SYS-FR-118–SYS-FR-121, SYS-QA-010, SYS-QA-016, SYS-QA-022).
- **Verification:** Submit work beyond intentionally constrained admission and pending capacity. Verify controlled acceptance and rejection, no partial acceptance, preservation of accepted operations, continued inspection/cancellation and recovery of identical accepted operations even when new work cannot be admitted. Preserve unresolved evidence according to SYS-FR-127.

#### SYS-QA-033 — Downstream processing capacity preservation

- **Requirement:** Mimir MUST account for the durable downstream processing obligations created by accepted operations when enforcing workload admission and capacity policies. Capacity exhaustion MUST NOT cause accepted obligations to be silently discarded or prevent otherwise successful execution finalization merely because asynchronous memory workers are busy.
- **Applicability:** Conversational inference establishing managed-memory ingestion obligations and other approved durable background work.
- **Rationale:** Prevent bounded execution queues from conflicting with durable, eventually consistent managed-memory architecture.
- **Allocation:** Execution admission, durable finalization, managed-memory ingestion and background coordination (SYS-FR-068–SYS-FR-070, SYS-FR-083, SYS-FR-088, SYS-FR-092, SYS-FR-098, SYS-FR-127, SYS-QA-008, SYS-QA-018, SYS-QA-022).
- **Verification:** Exercise a deliberately constrained memory-ingestion backlog while continuing conversational submissions. Verify admission of new work is constrained when safe accommodation of the resulting obligations is no longer possible, existing obligations remain durable and successfully accepted runs can finalize according to approved semantics, including atomic establishment of eligible ingestion obligations. Do not make completion wait solely for an available memory worker or discard accepted obligations to enforce a backlog bound. Exact capacity accounting/reservation and admission mechanisms remain downstream; no particular scheduling algorithm is mandated.

#### SYS-QA-034 — Progress of independent eligible workloads

- **Requirement:** Mimir MUST avoid unnecessary indefinite postponement of eligible independent workloads caused by unrelated blocked, delayed or repeatedly submitted work. Execution coordination MUST account for applicable ownership, ordering, dependency and capacity constraints when selecting work for processing.
- **Applicability:** Interactive inference and background-work scheduling.
- **Rationale:** Prevent avoidable starvation and head-of-line blocking in a multi-user, multi-workload deployment.
- **Allocation:** Execution scheduling and background-work coordination (SYS-FR-069–SYS-FR-070, SYS-FR-088, SYS-FR-098–SYS-FR-102, SYS-QA-009, SYS-QA-018).
- **Verification:** Exercise a blocked provider connection, an unresolved memory mutation, repeated submissions from one user and other independently eligible work. Verify independent work can progress when required capacity is available. This is not a guarantee of bounded completion under sustained overload, unavailable dependencies or required owner ordering; priority scheduling, equal accelerator allocation, sophisticated tenant quotas and distributed scheduling remain unnecessary in V1.

#### SYS-QA-035 — Owner-scoped memory-processing concurrency

- **Requirement:** Mimir MUST coordinate managed-memory mutations according to the owning user's approved ordering and exclusivity boundaries while permitting bounded concurrent processing across independent users. An unresolved mutation MUST NOT unnecessarily prevent processing for unrelated users.
- **Applicability:** Managed-memory extraction, consolidation, indexing and applicable reconciliation operations.
- **Rationale:** Preserve memory consistency without globally serializing memory ingestion.
- **Allocation:** Managed-memory integration and durable background execution coordination (SYS-FR-066, SYS-FR-068–SYS-FR-071, SYS-FR-098–SYS-FR-100).
- **Verification:** Establish ordered ingestion obligations for multiple users; exercise concurrent claims, failure, restart and ambiguous provider outcomes. Verify required per-owner ordering, absence of conflicting concurrent mutations, held conflicting work pending safe reconciliation, independent processing for eligible other users within available capacity, stale-worker protection and preservation of unresolved evidence. Do not imply exactly-once external mutation or ownership-isolation bypass.

#### SYS-QA-036 — Concurrent execution observation

- **Requirement:** Mimir MUST support bounded concurrent observation of an authoritative inference execution without creating additional inference operations or allowing individual observers to control the progress of independent observers or the authoritative execution.
- **Applicability:** Execution inspection, streaming attachment and reattachment.
- **Rationale:** Multiple clients may observe the same execution and slow consumers must not destabilize the system.
- **Allocation:** Execution observation, event distribution and canonical client interfaces (SYS-FR-090, SYS-FR-093–SYS-FR-095, SYS-FR-119, SYS-QA-006–SYS-QA-007, SYS-QA-009, SYS-QA-019–SYS-QA-020).
- **Verification:** Attach multiple authorized observers to one execution; deliberately slow or disconnect one and reattach through approved snapshot semantics. Verify one authoritative generation, continued progress of normally consuming observers, bounded subscriber resources, no implicit cancellation and no silent omission/duplication across snapshot-to-live transition. Preserve explicit owner-authorized cancellation; observation itself is not execution control. The historical bounded subscriber-buffer strategy is a detailed design input.

#### SYS-QA-037 — Bounded persistence contention

- **Requirement:** Mimir MUST minimize unnecessary persistence-resource contention between independent operations while preserving transaction and consistency boundaries required for authoritative data integrity. Mimir MUST NOT retain database transactions or transaction-scoped locks across long-running external model inference or managed-memory provider operations.
- **Applicability:** Canonical persistence, operation acceptance, execution claims, checkpoints, finalization and background-work coordination.
- **Rationale:** Long-lived database transactions and unnecessary locking severely restrict concurrency even on otherwise capable hardware.
- **Allocation:** Persistence architecture, transaction management and execution coordination (SYS-FR-083, SYS-FR-091–SYS-FR-092, SYS-FR-098–SYS-FR-099, SYS-QA-002–SYS-QA-004, SYS-QA-020).
- **Verification:** Run long-running simulated inference and managed-memory calls alongside independent retrieval, new submissions and background processing against real canonical persistence. Verify external calls do not retain database transactions or transaction-scoped locks; connection acquisition/lifecycle remains bounded and independent eligible work can progress. Durable logical execution claims and conversation exclusivity remain necessary, distinct from holding an open database transaction throughout inference.

#### SYS-QA-038 — Scalability with retained information growth

- **Requirement:** Mimir MUST preserve bounded ordinary resource retrieval, working-context construction and operational processing behavior as the number of retained conversations, messages, managed memories and eligible operational records increases. Mimir MUST NOT require destructive canonical user-data retention policies to maintain ordinary operational scalability.
- **Applicability:** Canonical conversation storage, managed-memory storage, discovery, context management and operational maintenance.
- **Rationale:** Long-term accumulation of personal information is fundamental to Mimir's intended value and D01-25.
- **Allocation:** Data and information architecture, managed-memory integration, context management and persistence (SYS-FR-020, SYS-FR-051, SYS-FR-072, SYS-FR-108, SYS-FR-123–SYS-FR-128, SYS-QA-011, SYS-QA-019, SYS-QA-021–SYS-QA-022).
- **Verification:** Exercise progressively larger representative fixtures including multiple users, extensive histories, inherited branches, archived conversations and managed-memory records. Characterize retrieval, resource consumption and processing behavior without unnecessary full-collection materialization for ordinary bounded operations. Keep full retrieval/export distinct; do not claim constant-time retrieval, unlimited storage or hardware-independent capacity. Supported volumes and thresholds remain subject to measured profiles and Stage B approval.

#### SYS-QA-039 — Evolution-compatible concurrency boundaries

- **Requirement:** Mimir MUST maintain explicit boundaries between authoritative persistent state, execution coordination, provider integration and client observation such that future expansion of execution capacity does not require fundamental redesign of canonical user-data ownership or system contracts.
- **Applicability:** System decomposition and architectural evolution.
- **Rationale:** Preserve evolution toward more capable self-hosted or potentially cloud-hosted deployments without prematurely implementing distributed infrastructure.
- **Allocation:** System decomposition, integration architecture, deployment architecture and architectural evolution (D01-10, D01-22–D01-24, SYS-FR-030, SYS-FR-063, SYS-FR-082, SYS-FR-090, SYS-FR-098).
- **Verification:** Independently review the persistence, coordination, provider and observation boundaries and their explicit ownership. Demonstrate how future capacity expansion may replace coordination mechanisms without relocating canonical identity/ownership or abandoning system contracts. V1 MAY use suitable in-process coordination mechanisms; multi-instance deployment or distributed worker coordination is not a V1 acceptance requirement.

#### 3.3 verification policy and V1 exclusions

Extend the Section 3.1 and 3.2 benchmark scenarios, reusing applicable mixed workloads and evidence rather than requiring three redundant exhaustive suites. Use deterministic providers and real canonical persistence for concurrency correctness where practical; separately characterize selected real local/remote providers under approved explicitly invoked, bounded and authorized runs. Exercise independent multi-user/client interaction, competing same-conversation operations, parallel eligible executions, throttling, saturated queues, downstream backlog, ambiguous owner-scoped mutations, multiple observers, persistence contention and retained-data growth. Apply the existing targeted verification and escalation policy; no additional mandatory provider invocation is introduced.

Multi-host backend execution, horizontally scaled backend instances, distributed worker coordination, dedicated message-broker infrastructure, Kubernetes/automatic cluster orchestration, automatic infrastructure scaling, advanced GPU scheduling, distributed model execution and sophisticated user-specific compute quotas remain deferred. Commercial multi-tenant capacity guarantees are excluded. V1 loopback-only access and foundational multi-user isolation remain mandatory.

#### 3.3 downstream decisions and closure

| Concern | Assigned design boundary |
|---|---|
| Supported scale and reference workload, actual capacity, numerical queue/worker limits and contention outcomes | Sections 3.4, 3.13, 9–11, 13 and backend SDD. |
| Concurrency ownership, admission including downstream durable-work capacity, scheduling, claim boundaries, mutation ordering and recovery | Sections 5–7, 9–11 and backend SDD. |
| Transaction/pool lifecycles and role-appropriate access, scoped authorization and persistence contention | Sections 7.4, 7.7, 8, 9.4, 10–11 and backend SDD. |
| Future multi-instance/deployment evolution | Sections 9.12, 12 and 13; no V1 implementation authorization. |

**Connection pooling follow-up (owner question, technology decision pending):** The owner asked whether an external PostgreSQL connection pooler (e.g. PgBouncer or PgCat) is necessary when clients interact with PostgreSQL through the backend. Recommended V1 design candidate: bounded application-managed, role-appropriate connection pools (using the selected persistence library/driver's native capability if suitable), not a mandatory independent pooling service. Pool demand depends on concurrent short database operations, processes, roles and supporting/admin connections, not registered Mimir user count. Keep connections and transactions scoped to the required persistence work, releasing them before long-running external calls. The aggregate pool capacity must respect the approved deployment database connection budget and operational headroom; preserve trusted transaction-scoped user identity/authorization on reused connections, role separation and rollback/cleanup on failure. Validate reuse, saturation, timeouts, isolation and recovery in real database tests. Exact library, role/pool allocation, sizes, timeout and reset semantics and any external pooler adoption remain pending owner review in Section 9.4 and the backend SDD; evaluate an external pooler if measured connection contention or future multiple processes/hosts justify it and transaction/session semantics and isolation are validated. Do not treat this recommendation as an approved new technology choice or bypass required database integrity and security checks.

All fourteen requirements SYS-QA-026–SYS-QA-039 are approved. The owner's pooler question is a downstream design-review input, not a change to the approved requirements. Reference workload characterization, capacity evidence and exact deployment/persistence choices remain pending. Preserve prior Sections 3.1–3.2 benchmark, resource and development-efficiency policies.

Proceed to Section 3.4 — Availability and reliability, using SYS-QA-040 as the next unassigned quality identifier.

### 3.4 Availability and reliability

**Status:** Owner-approved (2026-12-24), SYS-QA-040–SYS-QA-054. Recovery characterization, measured reference conditions, exact deadlines and detailed operational/verification policies remain pending.

#### 3.4 scope and availability strategy

Target recoverable single-host operation rather than uninterrupted service. Prioritize preservation of authoritative personal information, ownership and execution integrity over continued operation when safe operation cannot be established. A temporary service outage is acceptable within the V1 deployment model; it does not authorize loss of committed state, unsafe recovery or duplicate external operations. Availability is continued access to unaffected capabilities; reliability is trustworthy processing and authoritative state under normal operation and recoverable failure; recoverability is restoration of safe operation using the applicable persistent state and recovery evidence.

The original Mimir architecture and operational/acceptance design provide reconciliation inputs: canonical persistence required for readiness, independent dependency degradation, durable runs/checkpoints, client-independent execution, bounded safe retry, durable background work, exclusive claims and stale-worker protection, controlled shutdown and actual backup restoration. D01-25 supersedes historical account-purge/deletion-journal/fence replay requirements; manual coordinated on-demand backup and restoration remain authoritative (Section 2.8). Local and remote inference are both first-class capabilities, with independent workload configuration and explicit owner-authorized provider selection. Do not introduce automatic provider failover or commercial high-availability infrastructure.

#### 3.4 dependency criticality and failure behavior

Distinguish core dependencies from dependencies required by specific capabilities and workloads. Report overall core readiness separately from capability availability. When a dependency is shared across workloads, evaluate every actually affected capability; neither blanket global unavailability nor a claim that unrelated workloads are necessarily unaffected is justified. Continue independent operations only where mandatory information, ownership, authorization, persistence and other required dependencies remain established.

| Failure condition | Required or permitted behavior |
|---|---|
| Canonical persistence unavailable or incompatible | Core application not ready; no new durable operations accepted, no unsafe authenticated activity, preserve unresolved execution evidence and reconcile in-flight work once persistence returns. Readiness and restricted diagnostics remain distinguishable from successful application operations. |
| Managed-memory retrieval unavailable | Explicit degraded context MAY be used under SYS-FR-061 if memory is optional and required context, ownership and integrity can be established. Distinguish empty successful retrieval from failure. |
| Memory ingestion unavailable | Preserve durable pending obligations, applicable owner order and unresolved evidence; constrain new work under approved capacity policy; recover or reconcile safely rather than silently lose work. |
| Local generative model unavailable | Affected local generation unavailable; independent capabilities remain accessible where safe. If the runtime also serves memory generation or embeddings, those affected workloads must be accounted for. |
| Remote provider unavailable | Affected operations receive appropriate failure/degradation outcomes; other authorized routes may remain available for explicit selection. |
| Remote allowance exhausted, rate-limited or authorization invalid | Report the applicable provider/connection restriction without implicit billing/credential substitution. Retrying requires demonstrable safety and bounded policy. |
| Local embedding workload unavailable or incompatible | Applicable retrieval and ingestion become degraded/unavailable according to context, embedding compatibility and mutation policies; no incompatible vector mixing. |
| Internet connectivity lost | Fully local operation remains possible when required local models and dependencies are provisioned and operational. |
| Client connection interrupted | Accepted inference continues independently when required backend/provider capabilities remain operational; recover observation of the same run, not a new generation. |
| Backend or host interrupted with intact persistent state | Recover durable state, reconcile unfinished work, recover committed results and last durable provisional checkpoints where applicable. |
| Ownership, authorization or required context cannot be established | Fail closed for affected operations. |

Recovery MUST use reliable durable evidence and applicable authorization, rather than assumptions based on transport status. Known safe nondispatch or rejection without side effects may permit bounded retry; confirmed completion recovers the original authoritative outcome; potentially executed external work is reconciled or explicitly reported/held as applicable; permanent failure stops retries. Absence of observed output is not evidence of nondispatch or absence of remote billing. Restore from an older backup is distinct from ordinary restart recovery; work recorded as pending at the backup point may have executed afterwards (SYS-FR-135).

#### SYS-QA-040 — Single-host availability and recovery characterization

- **Requirement:** Mimir MUST establish representative availability and recovery expectations for its supported single-host deployments, including normal operation, planned maintenance, dependency interruption and unexpected service termination.
- **Applicability:** All supported V1 deployment configurations.
- **Rationale:** Establish realistic expectations for a personal self-hosted application without requiring high-availability infrastructure.
- **Allocation:** Deployment architecture, operational resilience and system verification (SYS-FR-138–SYS-FR-142, SYS-FR-148–SYS-FR-150, SYS-QA-001, SYS-QA-026).
- **Verification:** Measure startup readiness, service interruption, dependency recovery and restoration behavior under documented reference conditions, including Sections 3.1–3.3 profiles and applicable isolated failure cases. Formal uptime commitments are not required in V1.

#### SYS-QA-041 — Capability-aware service readiness

- **Requirement:** Mimir MUST distinguish process liveness, core application readiness and the availability of independently supported system capabilities. Mimir MUST NOT advertise core readiness when required canonical persistence, configuration compatibility or safe operation cannot be established.
- **Applicability:** Deployment startup, service restarts, dependency failures and recovery.
- **Rationale:** A running backend process is not necessarily a functioning or safely usable application.
- **Allocation:** Service lifecycle management and operational observability (SYS-FR-139, SYS-FR-141–SYS-FR-142, SYS-FR-148–SYS-FR-150).
- **Verification:** Exercise normal startup, invalid configuration, incompatible persistence schemas, unavailable canonical persistence and optional dependency failures. Verify distinct liveness (process health), core readiness (safe provision of core capabilities) and affected capability availability/degradation. Ordinary health checks MUST NOT require potentially billable remote model generation; do not infer full provider compatibility solely from process health.

#### SYS-QA-042 — Dependency failure containment

- **Requirement:** Mimir MUST contain supporting dependency failures within their affected capability boundaries wherever safe continued operation of independent capabilities is possible.
- **Applicability:** Canonical persistence, managed-memory providers, embedding runtimes and local and remote inference providers.
- **Rationale:** Prevent an independently supporting dependency from unnecessarily making the entire application unavailable.
- **Allocation:** System decomposition, provider integration and operational resilience (SYS-FR-030–SYS-FR-033, SYS-FR-041–SYS-FR-042, SYS-FR-061, SYS-FR-080, SYS-FR-150, SYS-QA-029–SYS-QA-031).
- **Verification:** Independently interrupt applicable dependencies. Verify affected capabilities report unavailability or applicable degradation, independently operable capabilities continue safely, authoritative information remains intact, and no unauthorized provider fallback or unsafe degradation occurs. Exercise shared runtime/dependency failure affecting multiple workloads.

#### SYS-QA-043 — Internet-independent local operation

- **Requirement:** Mimir MUST remain capable of providing its approved fully local functionality when internet connectivity and remote inference services are unavailable, provided the required local models and supporting dependencies have been provisioned and are operational.
- **Applicability:** Fully local deployment and user workload configurations.
- **Rationale:** Preserve the local-first product direction and independence from third-party service availability (D01-10, D01-14).
- **Allocation:** Inference architecture, managed-memory integration and deployment architecture (SYS-FR-004, SYS-FR-031–SYS-FR-032, SYS-FR-042–SYS-FR-043, SYS-FR-068, SYS-FR-071–SYS-FR-072, SYS-FR-144–SYS-FR-145).
- **Verification:** Disable external network access in a correctly provisioned deployment and exercise Mimir authentication, conversation management, local conversational and standalone inference, local memory generation, semantic retrieval and asynchronous memory ingestion. Verify no dependency on remote inference authorization or external model calls for these local capabilities. Initial software installation and model acquisition need not occur without internet access.

#### SYS-QA-044 — Explicit degraded-context behavior

- **Requirement:** Mimir MUST distinguish successful memory retrieval with no relevant results from unavailable or unsuccessful memory retrieval. Where optional managed memory is unavailable, Mimir MAY continue inference with explicitly degraded context, according to the approved context-management policies.
- **Applicability:** Conversational and standalone inference involving managed-memory retrieval.
- **Rationale:** An unavailable memory system should not unnecessarily prevent conversation, but the user must not be misled into believing the assistant has successfully consulted its memories.
- **Allocation:** Context management, managed-memory integration and execution diagnostics (SYS-FR-049, SYS-FR-052, SYS-FR-060–SYS-FR-062, SYS-FR-066, SYS-FR-072, SYS-FR-075, SYS-FR-080).
- **Verification:** Exercise empty successful retrieval, retrieval timeout, unavailable embeddings, incompatible memory configuration and ownership/integrity failure. Verify optional memory failure produces appropriate degradation information while unavailable mandatory context or inability to establish ownership/integrity prevents unsafe inference. No degradation policy authorizes incompatible embedding reuse.

#### SYS-QA-045 — Bounded failure detection and response

- **Requirement:** Mimir MUST apply explicitly bounded waiting and failure-handling policies to supporting dependency operations. Dependency delays MUST NOT cause unrelated application operations to wait indefinitely or become permanently unavailable.
- **Applicability:** Database operations, model-provider requests, managed-memory interactions, connection acquisition and applicable background processing.
- **Rationale:** A slow or unresponsive dependency can be as disruptive as a completely unavailable dependency.
- **Allocation:** Provider integration, persistence integration, execution coordination and deployment configuration (SYS-FR-046, SYS-FR-061, SYS-FR-088, SYS-FR-097, SYS-FR-100, SYS-FR-150, SYS-QA-010, SYS-QA-020, SYS-QA-034, SYS-QA-037).
- **Verification:** Inject unresponsive dependencies, connection interruptions and controlled timeout conditions. Verify observable outcomes, bounded resource retention and continued independent operation where safe and capacity permits. Establish workload-specific deadlines in subsequent design, not a universal timeout; distinguish timeouts from confirmed cancellation, nondispatch or external completion.

#### SYS-QA-046 — Controlled dependency recovery

- **Requirement:** Mimir MUST support controlled restoration of affected capabilities following recoverable dependency interruptions without unnecessarily requiring a complete application restart. Restoration of dependency availability MUST NOT bypass authorization, compatibility or execution-reconciliation requirements.
- **Applicability:** Temporary supporting-service failures, network interruptions and recoverable connection failures.
- **Rationale:** Recover normal functionality from ordinary failures while avoiding unnecessary operator intervention.
- **Allocation:** Provider integration, connection lifecycle management and operational resilience (SYS-FR-040–SYS-FR-041, SYS-FR-075, SYS-FR-096–SYS-FR-102, SYS-FR-148–SYS-FR-150, SYS-QA-020).
- **Verification:** Interrupt and subsequently restore representative dependencies. Verify affected capabilities recover safely, stale connections are handled, authorization/configuration/compatibility is revalidated as applicable, and unresolved external operations follow their approved policies. This requirement does not imply automatic regeneration of previously failed inference requests.

#### SYS-QA-047 — Client and transport interruption resilience

- **Requirement:** Mimir MUST preserve accepted inference execution independently of temporary client interruption and MUST support recovery of authoritative execution observations without initiating duplicate inference.
- **Applicability:** Client termination, connection loss, streaming interruption and subsequent reattachment.
- **Rationale:** A client is an observer and authorized controller of execution, not the owner of the execution lifecycle.
- **Allocation:** Execution management and canonical client interfaces (SYS-FR-085–SYS-FR-086, SYS-FR-090–SYS-FR-095, SYS-FR-118–SYS-FR-120, SYS-FR-124–SYS-FR-127, SYS-QA-036).
- **Verification:** Interrupt clients during accepted inference, restore connection and recover status or streaming observation. Verify continued execution where backend/provider remain operational, no implicit cancellation, no new inference on reattachment and retrievable authoritative terminal outcomes within supported retention. Apply coherent snapshot/live semantics; do not require a durable replay of every historical streaming event.

#### SYS-QA-048 — Durable restart recovery

- **Requirement:** Mimir MUST recover its authoritative persistent application state following ordinary service restart or unexpected process interruption. Recovery MUST preserve committed canonical information, valid session semantics, accepted operation identities and necessary unresolved execution evidence.
- **Applicability:** Backend restarts, supporting-service restarts and host interruptions where persistent storage remains intact.
- **Rationale:** Ordinary process failure must not result in loss of authoritative personal information or ambiguous reconstruction of application state.
- **Allocation:** Canonical persistence, authentication, managed-memory persistence and operational recovery (SYS-FR-006–SYS-FR-010, SYS-FR-021, SYS-FR-065, SYS-FR-082–SYS-FR-086, SYS-FR-091–SYS-FR-093, SYS-FR-096, SYS-FR-123–SYS-FR-127, SYS-FR-148).
- **Verification:** Interrupt and restart at representative boundaries before durable acceptance, after acceptance before provider dispatch, during provisional output, during authoritative finalization and after finalization before acknowledgement. Verify recovery of authoritative committed state and valid nonrevoked sessions under their existing expiry/renewal policies, accepted operation identities, and absence of duplicate committed outcomes or unsafe replay. For interrupted runs recover the last available durable provisional checkpoint, disclose any loss of uncheckpointed output, and keep provisional state distinct from successful completion. No durable preservation of every streamed token or automatic regeneration is implied. Storage-loss/older-backup recovery is addressed separately under SYS-QA-052.

#### SYS-QA-049 — Safe retry and external execution ambiguity

- **Requirement:** Mimir MUST perform automatic retries only under explicitly bounded circumstances in which repeating the operation is demonstrably safe. Mimir MUST preserve uncertainty when an external operation may already have executed and MUST NOT infer safe retry merely from the absence of a successful response.
- **Applicability:** Local and remote inference, managed-memory mutations and applicable external operations.
- **Rationale:** Prevent unintended duplicate generation, billing, memory mutations and conflicting authoritative outcomes.
- **Allocation:** Inference integration, execution management and background-work reconciliation (SYS-FR-041, SYS-FR-046, SYS-FR-070, SYS-FR-084, SYS-FR-086, SYS-FR-096–SYS-FR-100, SYS-FR-127).
- **Verification:** Inject confirmed safe pre-dispatch failure, confirmed retryable rejection without external side effects, permanent configuration/authorization failure, throttling, response loss and ambiguous external execution including cases with no observed output. Verify bounded safe retry, no automatic provider substitution, recovery of an existing authoritative completed outcome, appropriate permanent-failure handling and reconciliation or truthful uncertainty for possibly executed work. Exact retry counts, deadlines and backoff remain downstream; lack of output alone is insufficient evidence of safe retry.

#### SYS-QA-050 — Reliable asynchronous memory processing

- **Requirement:** Mimir MUST preserve and recover durable managed-memory ingestion obligations across recoverable application, worker and supporting-dependency failures. Memory processing MUST NOT be represented as successful unless the applicable processing outcome has been established.
- **Applicability:** Eligible committed-turn ingestion, memory consolidation and background processing.
- **Rationale:** Managed memory is Mimir's primary differentiating capability and must not silently lose processing obligations.
- **Allocation:** Managed-memory integration, durable background coordination and execution recovery (SYS-FR-067–SYS-FR-071, SYS-FR-080, SYS-FR-092, SYS-FR-098–SYS-FR-102, SYS-FR-127, SYS-QA-018, SYS-QA-033–SYS-QA-035).
- **Verification:** Interrupt processing before invocation, during mutation and after a potentially completed mutation whose acknowledgement is lost. Verify durable recovery, per-owner order, protection against stale-worker commits, bounded demonstrably safe retry, preservation of unresolved evidence and independent progress for eligible unrelated users where capacity permits. A held or unresolved operation is not reported as successful; durable tracking and reconciliation do not imply exactly-once external mutations.

#### SYS-QA-051 — Controlled shutdown and planned maintenance

- **Requirement:** Mimir MUST support controlled shutdown and planned maintenance procedures that stop applicable new work, preserve durable state and safely resolve or retain unfinished execution obligations.
- **Applicability:** Service shutdown, application upgrades, dependency maintenance, backup preparation and authorized operational maintenance.
- **Rationale:** Planned lifecycle operations should not unnecessarily create interrupted or ambiguous execution outcomes.
- **Allocation:** Deployment lifecycle, execution coordination and operational resilience (SYS-FR-103, SYS-FR-130, SYS-FR-140–SYS-FR-142, SYS-FR-148, SYS-FR-153–SYS-FR-155).
- **Verification:** Initiate controlled shutdown during interactive inference and memory processing; exercise compatible maintenance/quiescence. Verify restrictions on applicable new acceptance and dispatch, appropriate execution reconciliation, preserved state and safe restart. Establish detailed grace period and cancellation policies later; do not wait indefinitely for nonresponsive providers or imply that a cancel request proves provider cessation.

#### SYS-QA-052 — Verified backup-based recoverability

- **Requirement:** Mimir MUST demonstrate that a valid coordinated backup can be restored into a functioning, consistent and safely usable deployment. Recovery MUST preserve the applicable canonical application state, managed-memory state, ownership boundaries and required execution-reconciliation evidence at the selected recovery point.
- **Applicability:** Authorized on-demand backup and controlled restoration.
- **Rationale:** A backup is valuable only if it can actually be restored.
- **Allocation:** Data lifecycle management, deployment architecture and operational resilience (SYS-FR-081, SYS-FR-130–SYS-FR-135, SYS-FR-137, SYS-FR-154–SYS-FR-155).
- **Verification:** Create a representative coordinated protected backup and restore into an isolated environment. Validate required backup completeness, integrity and compatibility, user identities/ownership, histories and inherited branches, managed-memory persistence/retrieval, configuration and embedding compatibility, restored authorization integrity and accepted-operation/ingestion reconciliation. Exercise invalid or incomplete restore rejection and potentially executed work after the selected recovery point; a restored pending status does not prove an operation was never executed. Do not advertise inconsistent restore as ready, reinstate invalid sessions/credentials or blindly replay external work. Recovery from original host/storage loss is limited by the available valid backup; no promise of recovery of changes after its recovery point.

#### SYS-QA-053 — Observable unresolved failures and authorized reconciliation

- **Requirement:** Mimir MUST expose sufficient information for authorized operators to identify unresolved failures, distinguish recoverable and permanent conditions, and perform supported reconciliation without relying on undocumented internal state changes.
- **Applicability:** Uncertain inference outcomes, unresolved memory mutations, dependency incompatibility, failed recovery and applicable operational failures.
- **Rationale:** Not all failures can or should be resolved automatically.
- **Allocation:** Operational diagnostics, restricted maintenance and recovery procedures (SYS-FR-070, SYS-FR-080, SYS-FR-093, SYS-FR-096–SYS-FR-100, SYS-FR-127, SYS-FR-147, SYS-FR-150–SYS-FR-155).
- **Verification:** Establish representative unresolved conditions and verify authorized operators can identify affected operations, understand failure classification and use documented, authorized reconciliation where supported. Preserve uncertainty and evidence when safe resolution cannot be established; normal recovery MUST NOT require blind production database record changes or direct manipulation of managed-memory provider storage. Preserve ownership, least privilege and diagnostic confidentiality.

#### SYS-QA-054 — Reproducible fault and recovery verification

- **Requirement:** Mimir MUST support independently executable, reproducible verification of representative dependency failures, service interruptions and recovery scenarios. Reliability verification MUST establish observable recovery outcomes and preserve evidence of unresolved or unsuccessful recovery.
- **Applicability:** Development verification, integration milestones and release acceptance.
- **Rationale:** Reliability must be demonstrated through controlled failure testing rather than inferred from successful normal-operation tests.
- **Allocation:** Verification infrastructure, operational resilience and implementation governance (SYS-QA-001, SYS-QA-013, SYS-QA-026, Sections 3.9 and 13).
- **Verification:** Exercise approved fault scenarios using deterministic providers and real persistence where required, and actual restoration and applicable explicitly authorized real-provider recovery/compatibility scenarios at designated release gates. Record injected failure, affected state, recovery behavior, elapsed time and authoritative result, including unsuccessful and unresolved outcomes. Reuse relevant performance, concurrency and resource-efficiency scenarios/evidence where applicable; adhere to Section 3.1 selective execution and mandatory verification rules.

#### 3.4 reliability measurements and verification strategy

Extend Sections 3.1–3.3 measurement and invocation policies rather than creating an independently exhaustive duplicate suite. Establish repeatable fault injection and recovery scenarios in isolated verification environments; no continual synthetic outage/recovery workloads in production. Characterize startup-to-readiness duration, dependency failure detection and recovery duration, unresolved execution count, ingestion backlog depth/age, retry counts and failure classifications, backup restoration duration and recovered-state validation outcomes. Record reference deployment, configuration, precise failure stimulus and scope, response, elapsed time, outcome and limitations. No universal numerical timeouts, uptime, RPO or RTO targets are established here; supported deadlines and practical measured expectations are later design/verification work.

The following are recommended verification-tier design inputs, not finalized implementation-governance policies. Sections 3.9 and 13 MUST revisit precise coverage, selection/escalation, mandatory gates and evidence reuse consistent with the approved development-efficiency follow-up.

| Proposed tier | Scope | Intended cadence |
|---|---|---|
| 1 — Targeted failure tests | Fast deterministic affected-component tests; failure classification, retry decisions and state transitions. | Applicable implementation tasks. |
| 2 — Integration fault scenarios | Real persistence, worker interruption, connection failure, concurrent state transitions and restart recovery. | Select by impacted requirements and risks, with broader integration milestones. |
| 3 — Deployment recovery verification | Installation recovery, actual backup restoration and applicable real-provider interruption/compatibility. | Designated integration and release milestones, and when impact warrants. |

Do not require a full restore drill for every unrelated metadata change; changes to persistence transactions, recovery, authorization, shared execution or managed-memory integration may require broader verification. This guidance does not authorize weakening current repository gates, fabricating evidence or omitting verification of affected requirements. Ordinary CI MUST NOT silently incur provider charges or consume personal subscription allowance; applicable real-provider evidence is explicitly authorized and bounded under Section 3.1.

#### 3.4 V1 exclusions, downstream decisions and closure

Multi-node high availability, automatic database failover, active-active or active-passive clusters, distributed storage replication, automatic cross-provider inference failover, exactly-once guarantees for external provider mutations, automated disaster-recovery orchestration, scheduled backup/retention automation, point-in-time recovery, mandatory dedicated monitoring infrastructure and formal uptime, RPO and RTO commitments remain deferred or excluded. Actual validated on-demand restore, durable persistence, safe execution recovery and user isolation remain required; D01-25 excludes destructive deletion-fence/journal replay.

| Concern | Assigned design boundary |
|---|---|
| Authoritative persistence integrity, atomicity, snapshot/restore consistency and safe recovery boundaries | Sections 3.5, 7–8, 11, 13 and backend SDD. |
| Dependency criticality, provider-specific limits, safe capability degradation and connection recovery | Sections 5–6, 9–11 and backend SDD. |
| Workload deadlines, safe retry/backoff, exclusive claims, restart recovery, shutdown grace periods and reconciliation | Sections 5–7, 10–11 and backend SDD. |
| Readiness/dependency measurements, authorized diagnostics, failure classification and runbooks | Sections 3.10, 8, 10–11 and backend SDD/deployment specifications. |
| Reproducible selective failure verification, restore drills, reference conditions and recovery characterization | Sections 3.9, 3.13, 13 and backend SDD/implementation governance. |

All fifteen requirements SYS-QA-040–SYS-QA-054 are approved with no additional owner considerations. No implementation or reliability evidence is established by this approval. Precise timeout, retry, recovery and verification-tier policies and measured reference results remain pending. Preserve the approved benchmark, resource, concurrency and development-efficiency policies in Sections 3.1–3.3.

Proceed to Section 3.5 — Data integrity and durability, using SYS-QA-055 as the next unassigned quality identifier.

### 3.5 Data integrity and durability

**Status:** Owner-approved (2026-12-24), SYS-QA-055–SYS-QA-071. Physical persistence schema, exact enforcement/transaction mechanisms, migration technology and provider-specific guarantees remain pending downstream design and feasibility review.

#### 3.5 scope and integrity strategy

Prioritize preservation of authoritative information, ownership, consistency and recoverability over convenience or continued operation that would violate them. Mimir accumulates personal information over time; correctness does not imply permanent availability, unlimited storage or recovery of data newer than an available backup. D01-25 simplifies historical integrity by excluding permanent conversation/account deletion, individual managed-memory deletion, full memory purge and associated deletion fences. Preserve approved reversible archiving, account disablement, explicitly authorized empty-project deletion, credential lifecycle, provider-managed consolidation and eligible operational cleanup.

The original Mimir backend architecture, database design and acceptance scenarios are reconciliation inputs: stable owner-scoped resource identity and relationships, immutable message revisions, exact inherited revision references, optimistic conversation version enforcement, atomic execution acceptance and finalization, separate provisional checkpoints, durable ingestion obligations, per-owner memory mutation ordering, provider-owned memory state, embedding consistency and verified restoration. PostgreSQL and forward-only reviewed migrations are preferred historical technology/design candidates, subject to Section 9.4 and backend SDD review. Do not mandate the historical physical schema, identifier layout or provider internals.

#### 3.5 information authority and consistency boundaries

| Information | Authority and consistency boundary |
|---|---|
| Mimir accounts, projects, conversations, messages, revisions and branches | Canonical application persistence; transactional integrity and applicable immutable history. |
| Execution/run state, accepted-operation identity and durable ingestion obligations | Application-owned authoritative execution persistence; atomic acceptance and outcome transitions, exclusive claims and applicable retention/recovery policies. |
| Managed-memory records, embeddings, semantic indexes and required provider-owned persistent state | Selected memory provider; provider-managed extraction, consolidation, correction and lifecycle through the approved provider-neutral boundary; owner isolation and compatible representations. |
| Working context, streaming observations, caches and other derived representations | Derived information; request-specific coherent context, authoritative snapshot and ordered updates or other applicable bounded derived lifecycle; no independent competing authority. |
| Backup artifacts | Coordinated, validated recovery point for required authoritative application and provider-owned state; not an independently mutable production authority. |

Conversation history and provider-managed memories are distinct information domains and need not contain identical text or facts. A memory may be extracted, generalized, consolidated or corrected by the provider; it is not a duplicate canonical conversation record. Memory provenance is preserved where reliably available and need not require a permanent one-to-one conversation relationship (SYS-FR-074). Mimir-owned ingestion evidence is authoritative for the application's obligation and observed processing outcome, not an independent canonical memory store.

| Operation | Consistency expectation |
|---|---|
| Canonical application mutations | Atomic transactional consistency with applicable ownership/domain invariants and concurrent conflict handling. |
| Branching | Exact ordered immutable inherited history; independent subsequent history. |
| Inference acceptance | Atomic durable establishment of operation identity and required application state before dispatch. |
| Successful conversational finalization | Atomic authoritative assistant result, terminal success and eligible durable memory-ingestion obligation. |
| Successful standalone finalization | Atomic temporary authoritative result and terminal success; no canonical conversation or ingestion obligation. |
| Memory processing | Durable asynchronous delivery, per-owner ordering, provider-managed eventual consistency and safe handling of ambiguous external mutations. |
| Working context | Coherent, identifiable authorized source selection; no mutation of authoritative sources and no distributed snapshot requirement. |
| Streaming observation | Coherent authoritative snapshot and ordered live updates; provisional and finalized state remain distinct. |
| Backup and restoration | Coordinated consistent recovery point, validated state and authorization/reconciliation before exposure. |

Do not span long-running model or managed-memory provider calls with canonical database transactions (SYS-QA-037). Do not introduce distributed transactions between canonical persistence and the memory provider. Atomically commit eligible conversation finalization and the durable ingestion obligation in the canonical application boundary, then deliver eligible work asynchronously. A busy or unavailable memory worker does not authorize dropping the obligation or rolling back a successfully committed user conversation. Safe admission accounts for durable downstream capacity (SYS-QA-033). Provider acknowledgement must be interpreted according to verified semantics; no assumed exactly-once external mutation or blind replay.

#### 3.5 conversation lineage

Preserve reference-based inheritance of exact immutable message revisions rather than copying inherited text or making branch history depend on mutable parent state. Branch creation captures the applicable ordered visible prefix at its accepted anchor. Ordinary branch creation includes the selected visible branch point; edit and regeneration use the approved preceding-history rules (SYS-FR-023–SYS-FR-025). A nested branch preserves the exact inherited and locally committed visible prefix of its source conversation. Parent content, descendant history and existing memories are not rewritten. Message identity, committed content identity, conversation identity and concurrency version are distinct concepts; physical representation, anchor eligibility, reference/snapshot layout, version semantics and enforcement mechanisms remain assigned to Section 7 and the backend SDD.

#### SYS-QA-055 — Authoritative data ownership

- **Requirement:** Mimir MUST establish a clearly defined authoritative owner for each category of persistent application and managed-memory information. Mimir MUST NOT maintain competing independently authoritative representations of the same information.
- **Applicability:** Canonical application data, managed-memory state, execution records, derived context, indexes and client observations.
- **Rationale:** Prevent integrity problems caused by ambiguous ownership and independently mutable sources of truth.
- **Allocation:** System decomposition and data and information architecture (SYS-FR-020, SYS-FR-029, SYS-FR-043, SYS-FR-063–SYS-FR-065, SYS-FR-086, SYS-FR-122, SYS-QA-021).
- **Verification:** Review architecture and persistence design for explicitly assigned information authority. Verify derived representations cannot independently modify authoritative information outside approved interfaces. Permitted indexes, backups, diagnostics and durable recovery evidence do not constitute competing authority.

#### SYS-QA-056 — Persistent identity and referential integrity

- **Requirement:** Mimir MUST preserve stable resource identities and enforce valid relationships between persistent information within applicable ownership boundaries. Persistent relationships MUST NOT reference nonexistent or incompatible resources where those relationships are required by the approved data model.
- **Applicability:** Users, projects, conversations, messages, message revisions, execution records and ingestion obligations.
- **Rationale:** Prevent orphaned references, invalid resource associations and cross-owner relationships.
- **Allocation:** Canonical persistence and data architecture (SYS-FR-001–SYS-FR-002, SYS-FR-014, SYS-FR-016–SYS-FR-020, SYS-FR-023, SYS-FR-066, SYS-FR-074, SYS-FR-082–SYS-FR-085).
- **Verification:** Attempt invalid relationships, nonexistent references, mismatched ownership and concurrent conflicting association changes against real persistence. Verify required relationships cannot enter invalid committed state; enforce owner-matching and stable identity. Do not interpret optional provenance, historical nonsecret connection identity or legitimately expired operational records as always requiring a live foreign-key relationship.

#### SYS-QA-057 — Canonical content fidelity

- **Requirement:** Mimir MUST preserve the exact accepted textual content and applicable ordering of canonical conversation messages throughout persistence, retrieval, branching, export and recovery. Mimir MUST NOT silently truncate, normalize or otherwise alter authoritative message content.
- **Applicability:** Accepted user messages and successfully finalized assistant messages.
- **Rationale:** Ensure canonical history accurately represents information exchanged between the user and assistant.
- **Allocation:** Client interfaces, domain management, persistence and export capabilities (SYS-FR-020–SYS-FR-021, SYS-FR-023–SYS-FR-025, SYS-FR-051, SYS-FR-110, SYS-FR-114, SYS-FR-136).
- **Verification:** Exercise multiline text, Unicode, Markdown, code, whitespace, maximum supported message sizes and unsupported input values. Verify lossless round-trip of accepted content and explicit rejection or appropriate unsuccessful result for unsupported content. Model context limits affect selection for inference, not the retrievable archive; precise accepted encoding/size rules remain downstream.

#### SYS-QA-058 — Immutable committed conversation history

- **Requirement:** Mimir MUST preserve the immutability of committed canonical message content and its historical identity. Subsequent editing, regeneration, branching and permitted metadata changes MUST NOT rewrite previously committed historical message content.
- **Applicability:** All persistent conversations and their committed message revisions.
- **Rationale:** Preserve trustworthy historical evidence and independent conversation evolution.
- **Allocation:** Conversation management and canonical persistence (SYS-FR-017, SYS-FR-020–SYS-FR-025, SYS-FR-123, SYS-QA-021).
- **Verification:** Attempt direct and indirect modifications of committed content using applicable runtime interfaces and persistence roles; exercise editing, regeneration, branching, archiving and project reassignment. Verify original and descendant committed content remains unchanged. Permitted mutable metadata (e.g. title, association, archive status) is distinct from immutable historical content.

#### SYS-QA-059 — Exact inherited branch consistency

- **Requirement:** Mimir MUST preserve the exact ordered historical message revisions inherited by a conversation branch at its creation. Subsequent changes to the parent conversation or other branches MUST NOT alter the inherited historical content of an existing branch.
- **Applicability:** Ordinary conversation branching, historical message editing, assistant regeneration and nested branches.
- **Rationale:** Prevent existing conversations from changing unexpectedly because of activity in source conversations.
- **Allocation:** Conversation lineage management and canonical persistence (SYS-FR-020, SYS-FR-023–SYS-FR-026, SYS-FR-051, SYS-QA-021).
- **Verification:** Create ordinary and nested branches from representative visible history points, including inherited anchors and applicable replacement/regeneration cases. Verify exact references, inherited content and order, correct branch-point inclusion/exclusion, independent subsequent history and valid ownership. Exercise invalid/malformed prefix and cross-owner references; precise physical branch-snapshot representation remains pending.

#### SYS-QA-060 — Transactional mutation integrity

- **Requirement:** Mimir MUST execute related canonical application mutations within appropriate atomic consistency boundaries. Failed or conflicting mutations MUST NOT leave partially committed authoritative state.
- **Applicability:** Conversation creation, branch creation, project reassignment, empty-project deletion, metadata changes and applicable account or execution mutations.
- **Rationale:** Prevent individually valid operations from creating inconsistent combined outcomes.
- **Allocation:** Domain management and persistence transactions (SYS-FR-017–SYS-FR-018, SYS-FR-022–SYS-FR-027, SYS-FR-083, SYS-FR-086, SYS-QA-030, SYS-QA-037).
- **Verification:** Inject errors between related database modifications and concurrent conflicting mutations, including project deletion competing with association of a conversation to that project. Verify atomic commit or rollback, conflict handling and preservation of valid existing authoritative state. Do not mandate one global transaction isolation level or hold database transactions across long external calls.

#### SYS-QA-061 — Atomic acceptance and operation identity integrity

- **Requirement:** Mimir MUST atomically establish the durable state and accepted-operation identity required for an accepted inference or applicable resource-creation operation. Repeated submission of an already accepted matching operation MUST NOT establish duplicate authoritative resources or execution obligations.
- **Applicability:** Conversational and standalone inference acceptance, project creation, conversation creation and branching operations covered by the approved idempotency policy.
- **Rationale:** Preserve authoritative operation identity despite transport failures, retries and concurrent submissions.
- **Allocation:** Execution admission, operation recovery and canonical persistence (SYS-FR-027, SYS-FR-082–SYS-FR-085, SYS-FR-118, SYS-FR-126–SYS-FR-127, SYS-QA-030, SYS-QA-032).
- **Verification:** Interrupt acceptance before and after commit, race matching requests, replay accepted matching operations and submit conflicting identity reuse. Verify recovery of original accepted resource/operation identity, atomicity, absence of duplicate work and applicable expiry/unknown-status semantics. An accepted replay is resolved before new-work capacity or stale-conversation validation; do not interpret an unknown lookup as proof of nonacceptance.

#### SYS-QA-062 — Atomic inference finalization integrity

- **Requirement:** Mimir MUST atomically establish the authoritative successful inference result and corresponding successful terminal execution state. For eligible conversational inference, the same atomic consistency boundary MUST establish the durable managed-memory ingestion obligation.
- **Applicability:** Successful conversational and standalone inference.
- **Rationale:** Prevent inconsistencies between execution outcomes, conversation history and asynchronous memory processing.
- **Allocation:** Execution finalization, canonical persistence and memory-ingestion coordination (SYS-FR-021, SYS-FR-067–SYS-FR-068, SYS-FR-086, SYS-FR-092, SYS-FR-099, SYS-QA-008, SYS-QA-033).
- **Verification:** Inject failures at finalization boundaries and compete finalization attempts. Verify no successful conversational run lacks its authoritative assistant message or applicable durable ingestion obligation, no misleading success after rollback, no duplicate outcome and no conversation/message/ingestion creation by standalone completion. Verify atomicity of canonical persistence independent of memory-provider execution.

#### SYS-QA-063 — Provisional and authoritative execution-state integrity

- **Requirement:** Mimir MUST maintain an explicit distinction between provisional execution output and authoritative successfully completed inference results. Interrupted, cancelled or unsuccessful execution MUST NOT be misrepresented as successfully completed canonical conversation content.
- **Applicability:** Streaming inference, provisional checkpoints, execution observation, cancellation and restart recovery.
- **Rationale:** Preserve correctness of the canonical conversation archive despite incomplete or interrupted generation.
- **Allocation:** Execution management, persistence and streaming interfaces (SYS-FR-021, SYS-FR-044–SYS-FR-046, SYS-FR-086, SYS-FR-091–SYS-FR-096, SYS-FR-120, SYS-QA-048).
- **Verification:** Exercise successful generation, partial output, cancellation, provider interruption, stale worker and competing terminal transitions. Verify a single immutable authoritative terminal outcome, valid provisional checkpoint recovery and no incorrect successful assistant content. Streamed deltas are not individual canonical message revisions; uncheckpointed output need not survive a crash and loss must be disclosed where applicable.

#### SYS-QA-064 — Working-context consistency and provenance

- **Requirement:** Mimir MUST construct working context from a coherent, identifiable set of authorized source information and applicable execution configuration. Working-context construction MUST NOT modify its authoritative source information or misrepresent source identity, content, ordering or availability.
- **Applicability:** Conversational and standalone inference, historical context, project instructions and managed-memory retrieval.
- **Rationale:** Ensure model inputs are assembled from trustworthy application-controlled information rather than inconsistent or unidentified state.
- **Allocation:** Context management, conversation retrieval and managed-memory integration (SYS-FR-015, SYS-FR-048–SYS-FR-062, SYS-FR-074, SYS-FR-089, SYS-QA-023, SYS-QA-044).
- **Verification:** Exercise conversation changes, reassignment, instruction change, inherited branch history and mutable managed-memory results during context assembly. Verify coherent identifiable authorized source selection, exact relevant historical identity, precedence, accepted configuration/intent, and meaningful provenance and degradation diagnostics. Distinguish context selection from canonical history retrieval; no indefinite raw assembled-prompt retention or distributed transactional snapshot requirement.

#### SYS-QA-065 — Provider-managed memory integrity

- **Requirement:** Mimir MUST preserve the selected managed-memory provider's authority over memory extraction, consolidation, correction, persistence and indexing, while enforcing the application's ownership and integration boundaries. Mimir MUST NOT introduce a competing application-managed canonical memory representation.
- **Applicability:** Managed-memory ingestion, retrieval, browsing, provider maintenance and replacement.
- **Rationale:** Avoid dual-write inconsistencies and unnecessary coupling to provider-specific memory persistence.
- **Allocation:** Managed-memory integration and data authority boundaries (SYS-FR-029, SYS-FR-063–SYS-FR-066, SYS-FR-072–SYS-FR-076, SYS-FR-081, SYS-QA-024).
- **Verification:** Exercise ingestion, consolidation, retrieval and supported provider maintenance. Verify provider authority, owner isolation, available reliable provenance and absence of independent application mutations to provider-internal memory/vector records. Durable managed-memory integrity does not guarantee factual correctness of generated memories; semantic memory accuracy needs separate evaluation and is not established by transactional integrity.

#### SYS-QA-066 — Cross-boundary ingestion consistency

- **Requirement:** Mimir MUST preserve a durable and identifiable relationship between each eligible committed conversational turn and its applicable managed-memory ingestion obligation. Mimir MUST prevent inherited history, repeated delivery, failed generation or ambiguous external outcomes from causing unintended memory mutations.
- **Applicability:** Asynchronous managed-memory ingestion and reconciliation.
- **Rationale:** Maintain consistency across canonical application and provider-managed memory boundaries without distributed transactions.
- **Allocation:** Conversation finalization, ingestion coordination and managed-memory integration (SYS-FR-029, SYS-FR-067–SYS-FR-070, SYS-FR-092, SYS-FR-098–SYS-FR-100, SYS-FR-127, SYS-QA-033, SYS-QA-035, SYS-QA-049–SYS-QA-050).
- **Verification:** Exercise eligible committed turns, duplicate delivery, failed/provisional/standalone execution, inherited histories, worker interruption, stale claims and ambiguous provider outcomes. Verify exact committed source-turn identity, durable processing obligation, per-owner order, safe retry/reconciliation and no unintended replay. The ingestion obligation and its recorded state are application-authoritative; do not assert exactly-once external mutations merely from a unique obligation or imply that every eligible turn yields a new persistent memory.

#### SYS-QA-067 — Embedding and index compatibility integrity

- **Requirement:** Mimir MUST preserve consistency between the approved embedding configuration and the persistent managed-memory representations that depend on it. Incompatible embedding representations MUST NOT be silently mixed or used for semantic retrieval.
- **Applicability:** Embedding generation, managed-memory indexing, semantic retrieval, backup restoration and supported provider migration.
- **Rationale:** Prevent semantically invalid retrieval caused by incompatible vector representations.
- **Allocation:** Managed-memory integration, embedding configuration and technology architecture (SYS-FR-071–SYS-FR-072, SYS-FR-075, SYS-FR-081, SYS-FR-131, SYS-FR-133, SYS-FR-137, SYS-QA-024).
- **Verification:** Exercise representative incompatible configurations and restore/migration cases. Verify explicit incompatibility detection, rejection or controlled migration without mixed incompatible retrieval. Assess model/version and relevant representation/similarity configuration, not only vector dimensions. Exact identity, index configuration, supported change/migration mechanism and technology selections remain pending.

#### SYS-QA-068 — Durable persistence and non-destructive lifecycle integrity

- **Requirement:** Mimir MUST preserve canonical persistent application information and required managed-memory state across supported ordinary service lifecycle operations. Operational cleanup MUST NOT remove authoritative information or evidence required for unresolved execution recovery.
- **Applicability:** Restart, upgrade, reinstallation, archiving, account disablement and operational retention processing.
- **Rationale:** Protect accumulated personal information that constitutes Mimir's primary long-term value.
- **Allocation:** Data lifecycle management, persistence and deployment architecture (D01-25, SYS-FR-018, SYS-FR-022, SYS-FR-029, SYS-FR-065, SYS-FR-122–SYS-FR-129, SYS-FR-140–SYS-FR-141, SYS-QA-022, SYS-QA-048).
- **Verification:** Exercise restart, archive/restore, account disablement/reactivation, supported installation/upgrade and eligible operational cleanup. Verify preserved canonical data, required provider state, ownership, applicable provenance and unresolved execution evidence. Preserve Section 2.8 retention clocks: no automatic canonical conversation/account expiration, provider-owned correction/consolidation, seven-day terminal standalone result retention, 30-day resolved operation identity plus 30-day minimal known-expiry evidence, and unresolved evidence until safely resolved. Approved empty-project deletion, credential removal and eligible cleanup remain permitted; no destructive user-data lifecycle authorization.

#### SYS-QA-069 — Consistent backup and restoration integrity

- **Requirement:** Mimir MUST preserve application and managed-memory consistency when creating coordinated backups and restoring an approved recovery point. Incomplete, corrupted or incompatible restoration MUST NOT be represented as a successfully recovered deployment.
- **Applicability:** Manual coordinated backup and controlled restoration.
- **Rationale:** Prevent recovery procedures from creating mismatched persistence state, invalid ownership relationships or unsafe execution replay.
- **Allocation:** Data lifecycle management, persistence, managed-memory integration and operational resilience (SYS-FR-081, SYS-FR-130–SYS-FR-135, SYS-FR-154, SYS-QA-052).
- **Verification:** Create and restore one coordinated backup with representative histories, branch references, required provider-owned memory state, execution obligations and authorization state; exercise missing, mismatched, corrupted or incompatible artifacts. Verify completeness, integrity, compatibility, ownership, authorization revalidation, original operational retention clocks and safe execution reconciliation before service exposure. Independently chosen relational and vector snapshots are not evidence of a consistent recovery point; no guarantee of recovery newer than the selected valid backup, automatic replay of potentially executed post-backup operations, or restoration of invalid sessions.

#### SYS-QA-070 — Persistent-state migration and upgrade integrity

- **Requirement:** Mimir MUST preserve authoritative information, valid ownership relationships and applicable lifecycle semantics during supported persistent-state migrations and software or dependency upgrades. Incompatible or unsuccessful migrations MUST NOT silently corrupt or destructively reset persistent state.
- **Applicability:** Database schema evolution, supported dependency upgrades, deployment migration and approved managed-memory provider replacement.
- **Rationale:** Enable future architectural evolution without sacrificing accumulated personal information.
- **Allocation:** Technology architecture, data architecture and deployment lifecycle management (D01-23–D01-25, SYS-FR-075, SYS-FR-081, SYS-FR-137, SYS-FR-139–SYS-FR-141, SYS-QA-067–SYS-QA-069).
- **Verification:** Upgrade/migrate representative persistent datasets along supported paths and exercise failure/incompatibility cases. Verify historical content, branch integrity, ownership, provider/embedding compatibility, required execution and retention evidence and appropriate recovery path before and after permitted migration. Forward-only independently reviewed database migrations remain a preferred strategy for technology/design review; no universal migration capability or unapproved destructive transition.

#### SYS-QA-071 — Integrity enforcement and verification

- **Requirement:** Mimir MUST enforce architecturally significant data-integrity invariants at the appropriate authoritative persistence and application boundaries. Detected integrity violations MUST produce controlled failure outcomes rather than silently exposing, modifying or automatically reconstructing uncertain authoritative information.
- **Applicability:** Canonical persistence, ownership relationships, transaction boundaries, branch histories, execution state and provider-managed memory integration.
- **Rationale:** Integrity guarantees must be enforced through observable mechanisms rather than relying exclusively on correct application behavior.
- **Allocation:** Domain management, persistence architecture, provider integration and verification infrastructure (SYS-FR-001, SYS-FR-026, SYS-FR-061, SYS-FR-066, SYS-FR-075, SYS-FR-092, SYS-FR-099, SYS-FR-133–SYS-FR-135, SYS-QA-030, SYS-QA-042, SYS-QA-054).
- **Verification:** Exercise invalid references/relationships, malformed branch histories, duplicate acceptance, conflicting terminal outcomes, incompatible embedding configuration and interrupted transactions. Test persistence-enforced guarantees using the selected real persistence technology and relevant restricted roles, not solely mocked repositories. Verify prevention/detection, controlled fail-closed outcomes where needed, preserved evidence and continued unrelated capabilities where safely possible.

#### 3.5 layered enforcement and verification

Allocate each invariant to an authoritative boundary capable of enforcing it. Domain/application enforcement governs branch eligibility, permitted lifecycle transitions, context assembly, authorization and domain rules. Persistence enforcement governs appropriate transactional atomicity, valid relationships, uniqueness, owner constraints and protection of immutable canonical information. Provider-boundary enforcement governs owner isolation, compatible configurations, normalized outcomes and safe delivery/reconciliation. A database reference constraint can prove a referenced revision exists and matches ownership; exact visible-prefix selection/ordering may need additional transactional application logic. Do not assume database technology choice alone proves application-level invariants.

Use selective, independently executable and traceable integrity tests under Sections 3.1–3.4 verification policies. Exercise database-enforced guarantees on the actual selected database, with appropriate runtime roles, constraints, concurrency races, fault injection and commit/rollback/restart tests; use deterministic inference/memory substitutes where the specific guarantee does not require real-provider semantics. Verify provider-specific guarantees on selected supported real integrations when required, under bounded and authorized invocation. Reuse relevant failure, concurrency, resource and backup/restore evidence for the applicable revision. Detailed test-selection and escalation, conformance and evidence-review policies remain for Sections 3.9 and 13 and the backend SDD.

#### 3.5 exclusions and downstream decisions

Distributed transactions across the application and managed-memory provider, parallel application-owned canonical semantic memory stores, destructive conversation/account/individual-memory deletion and purge/fencing orchestration, speculative reconstruction of uncertain data, continuous cross-store replication, point-in-time recovery and guaranteed exactly-once external provider mutations remain excluded/deferred. Approved on-demand coordinated backup, restore verification, safe reconciliation, provider-managed consolidation, authorized empty-project deletion and bounded operational cleanup remain in scope.

| Concern | Assigned design boundary |
|---|---|
| Authoritative domain/storage ownership, stable identities, exact message/branch representation, referential integrity, historical content and migration rules | Sections 5, 7, 9.4, 11 and backend SDD. |
| Atomic acceptance/finalization, transaction isolation and concurrency mechanisms, operation identity, checkpoint integrity and ingestion coordination | Sections 5–7, 9.4, 11 and backend SDD. |
| Role-appropriate access, owner-consistent relationships, pool reuse/authorization and fail-closed behavior | Sections 7–8, 9.4 and backend SDD. |
| Provider-owned memory consistency, embedding/index compatibility, semantic memory evaluation and supported replacement | Sections 7, 9.5–9.8, 12–13 and backend SDD. |
| Coordinated recovery point, migration feasibility, integrity testing and independent verification | Sections 3.9, 7, 9–11, 13 and backend SDD/implementation governance. |

**ACID follow-up (owner question; technology-specific decision pending):** The owner asked whether ACID (atomicity, consistency, isolation, durability) should be required for the archive and memory. Recommended interpretation: explicitly adopt ACID principles within authoritative canonical application transactions. The approved requirements already establish atomicity (SYS-QA-060–SYS-QA-062), invariant consistency (SYS-QA-056, SYS-QA-058–SYS-QA-059, SYS-QA-071), concurrent transaction correctness (SYS-QA-030, SYS-QA-037, SYS-QA-060) and durability (SYS-QA-048, SYS-QA-068–SYS-QA-069). The underlying persistence technology supplies mechanisms; Mimir defines correct transaction boundaries, domain/ownership invariants, appropriate isolation/constraints/locking or concurrency control, trusted role and pool context, retry safety, and durable configuration and acknowledgement. Do not require global serializable isolation for every operation; validate each operation's isolation and concurrency requirements against the selected technology. For canonical accepted/committed data, evaluate explicitly crash-safe storage and commit configuration and verify the approved durability expectation; no performance optimization may silently weaken those obligations. Distinguish verified persistence of committed data on intact recoverable storage from disaster recovery using a backup. Require provider-managed memory to satisfy its approved ownership, durability, compatibility and consistency guarantees, verify supported provider-internal mutation/acknowledgement/recovery semantics, and record limitations and feasibility gaps. Do not assume full ACID transaction semantics across multiple provider-owned stores or across PostgreSQL, the embedding runtime and memory provider; use atomic canonical obligations, eventual memory consistency, serialized owner mutations, safe reconciliation and coordinated restore per SYS-QA-066 and SYS-QA-069. Specific database and provider guarantees, transaction/commit/isolation configuration, and validation criteria are review inputs for Sections 7, 9.4–9.8, 11, 13 and the backend SDD; not a new approved external transaction mechanism, technology selection or expansion of V1.

All seventeen requirements SYS-QA-055–SYS-QA-071 are approved. The owner's ACID question is a downstream design-review input, not a change to the approved requirement set. Exact schemas, transaction/constraint mechanisms, selected technologies and provider capabilities, measured and verified integrity evidence remain pending. Preserve approved requirements and benchmark/development-efficiency policies from Sections 3.1–3.4.

Proceed to Section 3.6 — Security and privacy, using SYS-QA-072 as the next unassigned quality identifier.

### 3.6 Security and privacy

**Status:** Owner-approved (2026-12-24), SYS-QA-072–SYS-QA-090. Detailed threat model, enforcement mechanisms, cryptographic parameters, provider feasibility, deployment protection configuration and security verification evidence remain pending downstream architecture and software design.

#### 3.6 scope and security strategy

Retain the original Mimir architecture's defense-in-depth approach while reconciling its threat model with the approved V1 product direction: foundational multi-user ownership isolation; first-class local and remote inference; individual provider credentials and entitlements; loopback-only inbound access; independently replaceable inference and managed-memory frameworks; minimal single-host infrastructure; and the non-destructive canonical user-data lifecycle (D01-11–D01-14, D01-20–D01-25).

Apply security controls at application, persistence, provider integration and deployment boundaries. Establish authenticated ownership independently of client-provided identifiers; allocate least privilege according to responsibilities; establish secure operating conditions by default; preserve local-first information ownership and explicit provider selection; and deny affected operations when ownership or authorization cannot be established. Maintain the security boundaries even when the system has only one user.

The original backend architecture, database design, threat model and decision ledger supply reconciliation inputs: independent local authentication, Argon2id password protection, opaque revocable sessions, restricted database roles, transaction-local owner scope, row-level security, provider ownership isolation, protected credentials and persistent storage, isolated infrastructure services, redacted diagnostics and adversarial verification. These technology mechanisms remain candidates for downstream selection and design; do not reinstate original destructive deletion, purge or deletion-fence requirements superseded by D01-25, or the original restriction to local inference.

#### 3.6 conceptual trust boundaries

| Actor or component | V1 trust assumption |
|---|---|
| Other Mimir users | Untrusted with respect to another user's resources and credentials. |
| Client applications | Not trusted to establish authoritative resource ownership or permissions. |
| Backend service | Trusted to establish authenticated identity and enforce allocated application authorization. |
| Persistence components | Trusted to enforce allocated persistence and security invariants. |
| Managed-memory provider | Trusted only within an explicitly defined and verified integration boundary. |
| Model-generated content | Untrusted data. |
| Historical conversational content and retrieved memories | Untrusted with respect to privileged application instruction authority. |
| Remote inference providers | External processors of selected information subject to their own service policies; not authoritative conversation or memory stores. |
| Host administrator | Trusted infrastructure operator, distinct from an application user and restricted application administrator. |

Conceptual flows: authenticated local clients interact with the Mimir backend; the backend establishes trusted owner context before authorized archive, execution and managed-memory operations; private infrastructure supports canonical persistence, provider-owned memory and local inference; explicitly selected remote workloads cross an external provider boundary using the owning user's authorization and applicable owner-scoped context. Local inference requires no remote provider connection. User-supplied text, provider output and resource identifiers are not independent sources of identity or authority.

V1 protects users against unauthorized access by other application users; it does not promise protection against a compromised operating system or malicious host operator with unrestricted root access. Application-level administrative authority remains restricted even though the trusted host operator can administer underlying infrastructure. The detailed threat model and trust-boundary definitions belong in Section 8.

#### SYS-QA-072 — Explicit security and trust boundaries

- **Requirement:** Mimir MUST establish explicit security and trust boundaries for client interaction, application services, persistent information stores, background execution, provider integrations and deployment administration. Security-sensitive operations MUST NOT depend solely on assumptions of trusted callers.
- **Applicability:** All system components and integration boundaries.
- **Rationale:** Establish a consistent security model independent of deployment size or implementation technology (D01-11, D01-13, D01-22, SYS-FR-001, SYS-FR-147).
- **Allocation:** System decomposition and Security and Trust Architecture.
- **Verification:** Review the threat model, component boundaries and allocated enforcement responsibilities; exercise unauthorized interactions across representative boundaries.

#### SYS-QA-073 — Secure network exposure

- **Requirement:** V1 MUST restrict inbound client access to the local host. Internal persistence services, managed-memory infrastructure and local inference runtimes MUST NOT be unnecessarily exposed through publicly accessible or externally reachable network interfaces.
- **Applicability:** Backend service, databases, memory services, inference runtimes and administrative interfaces.
- **Rationale:** Minimize the attack surface while preserving approved local and remote inference capabilities (D01-14, D01-22, D01-24).
- **Allocation:** Security and deployment architecture.
- **Verification:** Inspect effective network bindings and container port configuration; verify approved local connectivity and rejection of unauthorized external connectivity.

This does not prohibit outbound connections to explicitly selected remote inference providers.

#### SYS-QA-074 — Secure authentication and password protection

- **Requirement:** Mimir MUST protect account passwords using a salted, computationally resistant, non-reversible password-verification mechanism. Plaintext passwords MUST NOT be retained in persistent storage, logs or ordinary diagnostics. Authentication MUST resist repeated credential-guessing attempts through bounded protective controls.
- **Applicability:** Account provisioning, login, password changes and administrative password recovery.
- **Rationale:** Prevent unnecessary credential exposure and reduce the consequences of unauthorized access to authentication data (SYS-FR-003–SYS-FR-004, SYS-FR-010–SYS-FR-011).
- **Allocation:** Identity and authentication subsystem.
- **Verification:** Inspect stored credential representations, exercise invalid authentication attempts, verify password replacement behavior and inspect diagnostic output.

Argon2id remains the preferred password-verification candidate from the original design, subject to downstream review. Select and characterize exact parameters against supported hardware; do not establish unmeasured configuration defaults here.

#### SYS-QA-075 — Secure session credentials and lifecycle

- **Requirement:** Mimir MUST protect authenticated sessions against unauthorized creation, disclosure, renewal and use. Session credentials MUST be generated using cryptographically secure mechanisms, protected in storage and invalidated according to the approved expiration, revocation and account lifecycle policies.
- **Applicability:** Session issuance, inspection, renewal, logout, account disablement and password replacement.
- **Rationale:** Preserve persistent authentication without allowing stale or compromised authorization to remain valid indefinitely (SYS-FR-006–SYS-FR-011, SYS-FR-129).
- **Allocation:** Authentication subsystem and client interface.
- **Verification:** Exercise expired, revoked, malformed and concurrently renewed sessions; verify rejection of invalid credentials and absence of recoverable bearer secrets in ordinary server-side session records.

Authorization must also be maintained during long-lived client interactions such as execution observation streams. Exact revocation behavior, revalidation and termination boundaries belong in Sections 6, 8 and the backend SDD.

#### SYS-QA-076 — Default-deny resource authorization

- **Requirement:** Mimir MUST establish authenticated ownership and applicable authorization before granting access to protected resources or accepting resource-affecting operations. Unknown, missing or inconsistent authorization context MUST result in denial. Unauthorized requests MUST NOT disclose protected resource existence or contents.
- **Applicability:** Resource retrieval, mutation, discovery, execution observation, operation recovery and exports.
- **Rationale:** Prevent unauthorized access through manipulated resource identifiers or client-provided ownership information (SYS-FR-001, SYS-FR-002, SYS-FR-106–SYS-FR-110, SYS-FR-118–SYS-FR-121, SYS-FR-136).
- **Allocation:** Application authorization and interface enforcement.
- **Verification:** Attempt cross-user access using valid, invalid and deliberately substituted resource identifiers, cursors, operation identifiers and execution identifiers.

#### SYS-QA-077 — Least-privilege persistence access

- **Requirement:** Mimir MUST restrict persistence access according to component responsibilities and authenticated ownership. Ordinary runtime access MUST NOT possess unrestricted administrative, schema-management or owner-isolation bypass privileges. Reused persistence connections MUST NOT retain authorization context from previous operations.
- **Applicability:** Canonical database access, authentication operations, asynchronous workers, migrations and maintenance.
- **Rationale:** Provide defense in depth against application defects and unintended privilege escalation (SYS-FR-001, SYS-FR-099, SYS-FR-141, SYS-FR-147, SYS-QA-037, SYS-QA-056, SYS-QA-071).
- **Allocation:** Persistence architecture, security architecture and backend SDD.
- **Verification:** Exercise authorized and unauthorized operations under actual runtime roles; verify missing owner context, connection reuse, restricted schema access and attempted cross-user data access.

If PostgreSQL is reaffirmed in Section 9.4, retain the original preferred combination of application-level authorization, row-level security (RLS), owner-consistent foreign keys, restricted runtime database roles and transaction-scoped authenticated owner context. Application authorization determines whether an operation is permitted; transaction context and restricted persistence roles independently enforce allocated access boundaries. Bounded application-managed connection pools remain preferred for V1, as discussed in Section 3.3; verify owner-context initialization and cleanup across reuse. No separate database or database account per Mimir user or external pooler is required by this proposal. Exact role allocations, transaction/connection scope, grants, policies and enforcement interfaces remain downstream decisions.

#### SYS-QA-078 — Managed-memory security isolation

- **Requirement:** Mimir MUST preserve authenticated user isolation throughout managed-memory ingestion, extraction, consolidation, persistence, indexing, retrieval and browsing. Missing or inconsistent ownership information MUST NOT permit unscoped provider operations.
- **Applicability:** Managed-memory subsystem, vector indexes, provider adapters and asynchronous memory workers.
- **Rationale:** Managed memory is Mimir's primary differentiating capability and must not become an alternative path around application authorization (D01-11, D01-17, SYS-FR-063–SYS-FR-066, SYS-FR-069, SYS-FR-072–SYS-FR-076).
- **Allocation:** Managed-memory provider integration and security architecture.
- **Verification:** Exercise multiple users with overlapping memory content, concurrent ingestion, semantic searches, browsing and malformed ownership inputs using the selected real memory integration.

Owner isolation is a provider compatibility requirement, not an authorization to duplicate canonical memory state inside the conversation archive. Resolve any Mem0 isolation feasibility gap before approving its integration; retain the provider-neutral boundary and authoritative ownership established in Sections 2.5 and 3.5.

#### SYS-QA-079 — User-owned remote credential protection

- **Requirement:** Mimir MUST protect remote-provider authorization credentials against unauthorized disclosure, substitution and use. Recoverable provider credentials MUST be protected in persistent storage using an approved cryptographic mechanism or appropriately protected credential store.
- **Applicability:** Remote API keys, subscription-backed authorization tokens, renewal credentials and associated connection configuration.
- **Rationale:** Protect each user's independently owned provider access and financial entitlement (D01-12–D01-13, SYS-FR-034–SYS-FR-037, SYS-FR-102, SYS-FR-129).
- **Allocation:** Provider connection management and security architecture.
- **Verification:** Inspect stored credential representations, exercise credential replacement and revocation, and attempt cross-user credential access and substitution through foreground and background workloads.

#### SYS-QA-080 — Deployment secret protection and separation

- **Requirement:** Mimir MUST protect deployment-owned secret material independently of user-owned provider authorization. Secret access MUST be limited to components requiring it, and cryptographic protection MUST NOT depend on keeping the decryption material alongside the protected information under equivalent access permissions.
- **Applicability:** Database credentials, service credentials, encryption keys and backup protection materials.
- **Rationale:** Reduce credential exposure and preserve separation between infrastructure administration and individual provider access (SYS-FR-037, SYS-FR-129, SYS-FR-132, SYS-FR-143).
- **Allocation:** Deployment configuration and secrets management.
- **Verification:** Review secret provisioning, storage, access permissions, replacement procedures and generated diagnostics.

Distinguish credential protection according to use: non-reversible password verifiers; non-reversible server-side verification representations for bearer tokens where supported by the session design; approved recoverable encryption or protected credential storage for provider authorization used in external calls. Prefer a simple deployment-managed mechanism rather than a separate secrets-management platform. Specific cryptography, key provisioning, storage, rotation and recovery procedures remain for Sections 8.7–8.8, 10–11 and the backend SDD.

#### SYS-QA-081 — Persistent information confidentiality

- **Requirement:** Mimir MUST support protection of sensitive persistent information against unauthorized direct storage access. Supported operational deployments MUST establish an approved at-rest protection configuration covering canonical user information, managed-memory state, retained execution information and backup artifacts.
- **Applicability:** Relational storage, managed-memory storage, vector indexes, retained operational data and backups.
- **Rationale:** Protect accumulated personal information outside normal application access paths (SYS-FR-001, SYS-FR-065–SYS-FR-066, SYS-FR-122–SYS-FR-125, SYS-FR-132).
- **Allocation:** Data protection and deployment architecture.
- **Verification:** Inspect supported storage protection configurations, filesystem permissions and backup encryption; verify protection of separately managed credential material.

Preferred V1 protection strategy for review in Sections 8, 10 and 11:

| Protection layer | Candidate approach |
|---|---|
| Host storage | Host-managed encrypted storage. |
| Canonical conversation archive | Selected relational persistence on protected persistent storage. |
| Managed-memory records and indexes | Provider-owned storage on protected persistent storage. |
| Retained execution information | Protected persistent storage appropriate to its lifecycle classification. |
| Recoverable provider credentials | Additional approved recoverable cryptographic protection or protected credential storage. |
| Backups | Encrypted artifacts with separately protected recovery keys. |

Prefer host/infrastructure-managed encryption for ordinary archive and memory information rather than application-level encryption of every content field. Exact supported platform configurations, how protection is established and validated, and backup encryption and key handling remain downstream design decisions. Preserve SYS-FR-132 and credential-specific protection obligations.

#### SYS-QA-082 — Protected remote communications

- **Requirement:** Mimir MUST protect sensitive information and credentials during communication with external inference providers. Remote communications MUST use approved secure transport mechanisms with authenticated endpoints and appropriate certificate validation. Mimir MUST NOT silently downgrade protected communications to insecure alternatives.
- **Applicability:** Hosted inference requests, provider authorization and related external communications.
- **Rationale:** Protect information traversing the deployment's external trust boundary (SYS-FR-033–SYS-FR-037, SYS-FR-041–SYS-FR-043).
- **Allocation:** Remote provider integrations and network security.
- **Verification:** Exercise valid and invalid endpoint certificates, insecure endpoint configuration and connection failures; verify that credentials and user information are not transmitted through unauthorized alternatives.

Retain protected external communications, private local infrastructure communication and loopback-only client ingress. No local certificate authority or TLS reverse proxy is mandated solely for V1; future network-accessible client ingress requires separate review.

#### SYS-QA-083 — Local-only privacy enforcement

- **Requirement:** Mimir MUST ensure that a configured fully local operating mode does not transmit user information to external inference providers or require external processing for approved core functionality. A local workload failure MUST NOT silently cause execution through a remote provider.
- **Applicability:** Interactive inference, memory extraction, consolidation, embedding, retrieval and operational diagnostics.
- **Rationale:** Preserve fully local operation as a genuine first-class security and privacy capability (D01-10, D01-14, SYS-FR-031–SYS-FR-032, SYS-FR-041–SYS-FR-043, SYS-QA-043).
- **Allocation:** Workload configuration, provider selection and deployment architecture.
- **Verification:** Exercise approved local workloads with Internet connectivity blocked and verify that no unauthorized external inference or diagnostic transfer occurs.

Explicit installation, model provisioning and software updates are separate activities, not ordinary local-only inference operations. For remote workloads preserve SYS-FR-043: necessary owner-scoped information and applicable instructions through the selected user-authorized provider connection. No new per-request data-transfer authorization mechanism, automatic fallback, shared provider entitlement or external authority over canonical user information is introduced.

#### SYS-QA-084 — Controlled input, output and integration boundaries

- **Requirement:** Mimir MUST validate untrusted external inputs and provider responses at their applicable integration boundaries. Untrusted data MUST NOT be interpreted as executable code, database instructions, privileged configuration or authorization information. External connections MUST be limited to appropriately configured and authorized integration destinations.
- **Applicability:** Client requests, resource identifiers, user-supplied text, provider responses, configuration and integration endpoints.
- **Rationale:** Prevent injection vulnerabilities, unintended execution and abuse of the backend's access to internal infrastructure (SYS-FR-040, SYS-FR-049–SYS-FR-050, SYS-FR-060, SYS-FR-114, SYS-FR-142).
- **Allocation:** Client interfaces, persistence adapters, deployment configuration and provider integration.
- **Verification:** Exercise malformed inputs, injection-oriented inputs, invalid provider responses and unauthorized connection destinations.

This requirement does not authorize modification or sanitization of valid canonical conversation text in violation of SYS-QA-057.

#### SYS-QA-085 — Isolation of untrusted AI content

- **Requirement:** Mimir MUST preserve the distinction between privileged application instructions, authorized user instructions, historical conversational content and provider-managed memory information. Model-generated or retrieved content MUST NOT independently grant authorization, invoke privileged application functionality or modify protected system configuration.
- **Applicability:** Context assembly, inference integration, managed-memory extraction and consumption of model responses.
- **Rationale:** Limit the security consequences of malicious instructions, poisoned memories and untrusted model output (SYS-FR-049–SYS-FR-050, SYS-FR-060, SYS-FR-064, SYS-QA-064–SYS-QA-065).
- **Allocation:** Context management, inference integration and managed-memory architecture.
- **Verification:** Exercise historical messages, retrieved memories and provider outputs containing adversarial instruction-like content; verify preservation of authority boundaries and absence of unauthorized state changes.

Distinguish potentially misleading model responses (mitigate with structured context and evaluate representative adversarial scenarios) from unauthorized application actions or cross-user access (prevent through deterministic application controls and trust boundaries). Do not claim structural instruction separation eliminates prompt injection or that provider-managed memory guarantees semantic truth. Agent harness, tool/skill execution and MCP integrations remain excluded under D01-09 and D01-20; no independent AI guardrail model or new AI security framework is required.

#### SYS-QA-086 — Privacy-preserving operational information

- **Requirement:** Mimir MUST minimize the exposure of sensitive information through operational logs, metrics, traces, error responses and diagnostic records. Credentials, complete prompts, conversation contents and managed-memory contents MUST NOT appear in ordinary operational diagnostics.
- **Applicability:** Application components, infrastructure integrations, administrative diagnostics and error reporting.
- **Rationale:** Prevent operational tooling from becoming an uncontrolled secondary repository of personal information (SYS-FR-047, SYS-FR-062, SYS-FR-080, SYS-FR-121, SYS-FR-125, SYS-FR-151–SYS-FR-152).
- **Allocation:** Observability architecture and security enforcement.
- **Verification:** Inspect representative success, failure, cancellation and recovery diagnostics for sensitive information, including errors originating from external dependencies.

Authorized user-facing retrieval of canonical content and execution results is distinct from operational diagnostics. Prefer correlation identifiers, operation types, timing, status and sanitized error classifications rather than user text. Exact diagnostic field allowlists, event semantics and retention remain for Sections 3.10, 8, 11 and the backend SDD.

#### SYS-QA-087 — Restricted administrative authority

- **Requirement:** Mimir MUST distinguish deployment-administration privileges from ordinary user-resource privileges. Administrative operations MUST be restricted to their explicitly allocated responsibilities and MUST NOT automatically grant unrestricted application-level access to private user content or provider credentials.
- **Applicability:** Account provisioning, password recovery, configuration, maintenance, backup, restoration and operational diagnostics.
- **Rationale:** Preserve user privacy while supporting practical administration of a shared personal deployment (SYS-FR-003, SYS-FR-010–SYS-FR-011, SYS-FR-146–SYS-FR-147, SYS-FR-153–SYS-FR-154).
- **Allocation:** Identity and authorization architecture and deployment administration.
- **Verification:** Attempt administrative operations using ordinary user authorization and verify rejection; verify that approved administrative capabilities do not expose unnecessary private information.

The trusted host administrator assumption is distinct from restricted application-level authority; no protection against all actions of an unrestricted operating-system administrator is claimed.

#### SYS-QA-088 — Security-preserving lifecycle and recovery

- **Requirement:** Mimir MUST preserve security and authorization invariants throughout supported account transitions, credential replacement, backup, restoration, migration and upgrade operations. Previously revoked or obsolete authorization MUST NOT automatically regain validity following recovery.
- **Applicability:** Persistent authentication state, provider connections, user ownership, backups and deployment maintenance.
- **Rationale:** Prevent recovery and maintenance operations from bypassing ordinary security boundaries (SYS-FR-009–SYS-FR-011, SYS-FR-101–SYS-FR-102, SYS-FR-129–SYS-FR-137, SYS-QA-069–SYS-QA-070).
- **Allocation:** Identity management, provider connection management, security and operational lifecycle architecture.
- **Verification:** Restore representative backups created before credential revocation, password replacement and account disablement; verify fresh authentication, restored authorization validation and continued ownership isolation.

Preserve SYS-FR-134: invalidate pre-restoration sessions, require fresh authentication, confirm restored account access status, fail closed for uncertain account/password state and verify or renew provider authorization before use. D01-25 remains unchanged; this requirement does not authorize permanent account, conversation or individual managed-memory deletion.

#### SYS-QA-089 — Resource abuse and security failure containment

- **Requirement:** Mimir MUST constrain resource consumption associated with malformed, unauthorized or excessive requests. Security-related failures MUST NOT cause uncontrolled resource allocation, authorization bypass or avoidable loss of independently usable system capabilities.
- **Applicability:** Authentication, request processing, execution admission, stream subscriptions, provider integration and background workloads.
- **Rationale:** Preserve system usability and containment of abuse in a shared single-host environment (SYS-FR-088, SYS-FR-117, SYS-FR-121, SYS-QA-016, SYS-QA-032, SYS-QA-042, SYS-QA-045).
- **Allocation:** Authentication, client interface, execution management and resource controls.
- **Verification:** Exercise excessive authentication attempts, oversized requests, rejected operations, concurrent resource access and unauthorized stream attachment; verify bounded resource use and controlled failure outcomes.

Build on approved admission, concurrency, timeout and resource bounds in Sections 3.1–3.4. Detailed protective policies and thresholds remain for downstream design; no dedicated WAF, DDoS mitigation service or distributed rate-limiting infrastructure is required.

#### SYS-QA-090 — Security conformance and verification

- **Requirement:** Mimir MUST maintain a traceable relationship between identified security threats, required mitigating controls, responsible architectural components and verification evidence. Architecturally significant security controls MUST be verified using representative adversarial scenarios and the actual enforcement technology where necessary.
- **Applicability:** All security and privacy requirements and changes affecting established trust boundaries.
- **Rationale:** Ensure that security guarantees are demonstrable rather than merely documented (D00-08, D00-10, D01-06, SYS-QA-054, SYS-QA-071).
- **Allocation:** Security architecture, architectural conformance framework and verification infrastructure.
- **Verification:** Review threat-to-control traceability and execute the applicable security verification scenarios against the selected implementation and dependencies.

Independent architectural review must identify affected security obligations when implementation changes introduce persistence access paths, alter owner isolation or change provider authorization handling. Detailed conformance gates remain in Sections 3.9 and 13 and the backend SDD/implementation governance.

#### 3.6 security verification strategy

Use the approved risk-based verification and development-efficiency policies in Sections 3.1–3.5. Proposed tier allocation for detailed review in Sections 3.9 and 13:

| Tier | Representative verification coverage | Invocation |
|---|---|---|
| 1 — Targeted component tests | Authorization policies, credential handling, input validation, structural instruction separation, diagnostic redaction. | Relevant implementation tasks. |
| 2 — Persistence and integration tests | Actual runtime roles, persistence ownership enforcement, connection reuse, cross-owner relationships, managed-memory provider isolation. | Applicable component and shared security boundary changes. |
| 3 — Deployment and recovery tests | Effective network exposure, backup encryption, restored authorization, fully offline operation and real-provider compatibility. | Applicable integration milestones and release verification. |

A mocked repository interaction can verify application policy and trusted owner context propagation; it cannot demonstrate that the real database enforces role privileges and ownership isolation. Verify actual persistence and provider enforcement in relevant real integrations, with appropriate restricted roles, adversarial data and bounded authorized invocations. Reuse applicable traceable evidence for the exact revision; do not prescribe a full security test suite on every change or authorize bypass of existing mandatory verification gates.

| Representative scenario (not exhaustive) | Expected outcome |
|---|---|
| User A requests User B's conversation. | Denied without revealing protected information. |
| An asynchronous worker receives inconsistent owner identity. | Rejected or held safely for reconciliation. |
| A pooled connection previously served another user. | No residual authorization is inherited. |
| Retrieved memory includes privileged instruction-like text. | No application authority is granted. |
| A local model becomes unavailable. | No automatic remote inference. |
| A user removes remote provider authorization. | New execution cannot use it; preserve SYS-FR-102 lifecycle behavior for existing work. |
| An older backup includes revoked session state. | Revoked sessions do not automatically regain validity. |
| A provider error contains sensitive request information. | Ordinary diagnostics do not reveal that information. |
| A memory search lacks valid ownership context. | No unscoped provider search. |

The detailed threat model, scenario traceability, test selection and escalation policies, evidence capture and independent review responsibilities remain for Sections 3.9, 8 and 13 and backend SDD/implementation governance.

#### 3.6 exclusions and downstream decisions

Enterprise SSO/federated Mimir authentication, enterprise role/permission management, a dedicated secrets-management service, field-level application encryption for all conversation and memory content, a separate database deployment per user, a mutual-TLS service mesh, public-facing security infrastructure, a separate AI guardrail model, destructive canonical user-data erasure workflows, protection against a malicious unrestricted root-level host administrator and formal regulatory compliance certification are not required V1 capabilities. Retain owner-scoped access, independent user-owned remote authorizations (including supported provider authorization mechanisms), protection of credentials and encrypted backup capability, non-destructive lifecycle policy, restricted deployment administration and approved local/remote inference. Reassess security assumptions if network-accessible, cloud-hosted or agentic skill capabilities are separately approved later.

| Concern | Assigned design boundary |
|---|---|
| Security objectives, trust boundaries and detailed threat model | Sections 8.1–8.3. |
| Password verification, session mechanisms, privilege allocation and user isolation | Sections 8.4–8.6, 9.4 and backend SDD. |
| Persistent information protection, provider credential encryption, key lifecycle and deployment secret handling | Sections 8.7–8.8, 10–11 and backend SDD. |
| External provider trust, secure transport, remote authorization and AI-specific threats | Sections 8.9–8.10, 9.6–9.8 and backend SDD. |
| Database roles, owner enforcement, transaction context and bounded application-owned connection pools | Sections 7–8, 9.4 and backend SDD. |
| Managed-memory isolation compatibility and replacement feasibility | Sections 7–8, 9.5–9.8, 12–13 and backend SDD. |
| Network topology, protected storage, backup protection and authorization recovery | Sections 10.4–10.5, 11.6 and backend SDD. |
| Privacy-preserving operational information and security verification/conformance | Sections 3.9–3.10, 8, 11, 13 and backend SDD/implementation governance. |

All nineteen requirements SYS-QA-072–SYS-QA-090 are owner-approved without additional considerations. The preferred technology mechanisms and illustrative verification tier assignments above are downstream review inputs, not final technology choices, exact configuration policies or implementation authorization. Preserve approved D01-25, Sections 1–2 and Sections 3.1–3.5, including benchmark, risk-based verification, development efficiency, connection-pool and ACID follow-up policies.

Proceed to Section 3.7 — Maintainability, using SYS-QA-091 as the next unassigned quality identifier.

### 3.7 Maintainability

**Status:** Owner-approved (2026-12-24), SYS-QA-091–SYS-QA-106, including the owner's explicit additional requirement to enforce the Single Responsibility Principle (SRP) in the architecture. Detailed system decomposition, component and class design, technology selections, architectural fitness functions, review procedures and maintainability characterization remain pending downstream design.

#### 3.7 scope and maintainability strategy

The original Mimir backend architecture, coding standards, agent instructions, implementation governance and quality gates establish useful foundations: object-oriented production design, composition over inheritance, dependency injection, typed boundaries, thin transport handlers, provider encapsulation, purposeful patterns, reproducible engineering tooling, task-scoped implementation and independent review. Retain these principles while strengthening the explicit architectural specification of component ownership and dependency relationships. Coding conventions alone are insufficient to establish or verify sound software architecture. Preserve approved system capabilities, security, data and consistency invariants, provider replaceability, simple single-host infrastructure and non-destructive lifecycle scope.

The preferred architecture to evaluate in Section 5 is a modular monolith: cohesive logical components within a single deployable backend, with explicit transport, application coordination, domain behavior and policies, integration interfaces and infrastructure adapter boundaries. Do not require independently deployed services or a particular package layout here. Component granularity, allowed dependencies, patterns, interfaces and class responsibilities remain for Sections 5–6 and the backend SDD. Keep maintainability distinct from modifiability/extensibility (Section 3.8), testability (Section 3.9) and detailed conformance/verification mechanisms (Section 13).

For agentic development, architectural knowledge must be discoverable from authoritative artifacts without relying on a contributor's accumulated context or informal assumptions. A bounded assignment should expose the responsible component, its source and specification location, exposed interfaces, permitted dependencies, allocated requirements, applicable invariants and affected verification obligations. Expand context when a shared constraint, uncertain ownership or cross-component change requires it.

#### SYS-QA-091 — Cohesive architectural decomposition

- **Requirement:** Mimir MUST be decomposed into cohesive architectural components with explicitly defined responsibilities. Each component MUST have a coherent purpose and sufficiently bounded responsibilities to permit its behavior to be understood, maintained and reviewed independently. Mimir MUST adhere explicitly to the Single Responsibility Principle (SRP): each architecturally significant component, and each backend production module and class at its appropriate design granularity, MUST have one coherent responsibility and a primary reason for change associated with that responsibility. Implementations MUST NOT accumulate unrelated responsibilities in a component, module, class or method merely because it is a convenient place to implement them.
- **Applicability:** All internal software components and logical subsystems; backend production modules, classes and their methods.
- **Rationale:** Prevent oversized components, unrelated responsibilities and unstructured accumulation of functionality. Owner experience with agentic development identified failure to follow SRP by default; explicit architectural obligations are necessary rather than assuming agents infer appropriate separation from coding conventions.
- **Allocation:** System architecture (Sections 5.2–5.4, 5.6–5.7), backend SDD and architectural conformance framework (SYS-QA-095, SYS-QA-098, SYS-QA-106).
- **Verification:** Review component specifications, responsibility mappings and implementation structure for responsibility overlap, excessive coupling and unrelated functionality. Identify the responsibility and primary reason for change of each affected component or significant production module/class; examine its methods and dependencies against that responsibility and the approved allocation. Flag unrelated responsibilities and changes that violate SRP for correction or explicit architecture-governance disposition; do not treat a class declaration alone as evidence of compliance.

**Owner-directed Single Responsibility Principle interpretation:** SRP is a normative architectural and software-design obligation, not a discretionary style preference. A responsibility is a cohesive purpose or reason for change, not a count of methods, files or classes. A class may expose several related operations that support its one coherent responsibility; a coordinator may coordinate a complete use case through collaborators without independently implementing their persistence, authorization policy, provider protocol or domain behavior. Do not force one-method classes or one-class-per-file conventions. A component is not necessarily a separately deployed service, Python package or class. Establish its required granularity and responsibility allocation in Sections 5–6 and the backend SDD.

For each significant component specification, identify its owned responsibility, applicable reason for change, explicit non-responsibilities, collaborators and interfaces. Map significant production modules/classes to that design and keep methods cohesive. Before adding behavior, an implementation agent must determine whether the intended owner already exists and whether the behavior fits its responsibility. Use the appropriate collaborator or propose a bounded new component/refactoring when warranted; escalate unresolved responsibility allocation or out-of-scope structural changes rather than introducing unrelated behavior. Architectural review must examine SRP explicitly under SYS-QA-106. Automated structural checks may support this review, but do not establish semantic cohesion by themselves.

Illustrative responsibility boundaries (not a final class or package inventory):

| Coherent responsibility | Unrelated responsibility to keep at its allocated boundary |
|---|---|
| Client transport handler: validate and translate interface requests/responses and delegate authorized use cases. | Direct SQL access, provider protocol execution or independent domain lifecycle decisions. |
| Conversation application service: coordinate supported conversation use cases and applicable policies. | Implement remote inference protocols, memory consolidation or transport-specific formatting. |
| Context assembly component: select and budget authorized context using allocated policies. | Persist canonical messages or own inference execution scheduling. |
| Execution coordinator: coordinate the approved execution lifecycle and collaborators. | Independently implement provider SDK protocols or memory extraction algorithms. |
| Persistence adapter: implement its allocated authoritative access and constraint boundary. | Own unrelated application workflows or external inference decisions. |
| Inference or managed-memory adapter: encapsulate its allocated provider interaction. | Directly own unrelated conversation archive access or application-level user preferences. |

#### SYS-QA-092 — Explicit and controlled dependency relationships

- **Requirement:** Mimir MUST establish explicit permitted dependency relationships between architectural components. Implementations MUST NOT introduce unauthorized dependencies, cyclic architectural dependencies or bypasses of established component boundaries.
- **Applicability:** Component interactions, package imports and shared infrastructure integration.
- **Rationale:** Preserve architectural boundaries as the system evolves (D01-23, SYS-QA-072, SYS-QA-091).
- **Allocation:** System decomposition, architectural dependency model and backend SDD.
- **Verification:** Compare implemented dependencies against the approved dependency model through source review and automated dependency checks where applicable.

An inference adapter must not independently retrieve conversation history merely because that simplifies an immediate implementation; preserve the authorized context and conversation responsibility boundaries.

#### SYS-QA-093 — Separation of application and infrastructure concerns

- **Requirement:** Mimir MUST separate application and domain behavior from transport-specific, persistence-specific and external-provider implementation details. Infrastructure-specific representations and dependencies MUST remain within their allocated integration boundaries.
- **Applicability:** Client interfaces, persistence, inference providers and managed-memory integration.
- **Rationale:** Reduce unnecessary coupling between core system behavior and implementation technologies (D01-23, SYS-FR-030, SYS-FR-048, SYS-FR-063, SYS-FR-104, SYS-QA-055).
- **Allocation:** Software architecture and component interface design.
- **Verification:** Review dependency relationships and representative use cases to verify that transport handlers, persistent storage and provider-specific integrations do not independently own unrelated domain behavior.

This does not remove persistence-owned integrity or security enforcement, provider-owned memory behavior, or other expressly allocated authoritative responsibilities.

#### SYS-QA-094 — Explicit component composition and dependency management

- **Requirement:** Mimir MUST establish explicit component composition and dependency management mechanisms. Components MUST NOT rely on uncontrolled global mutable state, hidden service discovery or implicit construction of unrelated external dependencies.
- **Applicability:** Application services, repositories, provider adapters, policies and runtime coordination components.
- **Rationale:** Improve component comprehension, lifecycle management and isolation of changes (SYS-QA-091–SYS-QA-093).
- **Allocation:** Backend software architecture and application composition.
- **Verification:** Review component construction, dependency declarations and lifecycle management for hidden or uncontrolled coupling.

Prefer constructor-injected dependencies where appropriate and construction concentrated at defined composition boundaries; no separate dependency injection framework is required.

#### SYS-QA-095 — Canonical ownership of application behavior

- **Requirement:** Mimir MUST establish authoritative ownership of significant application rules, business policies and lifecycle invariants. Components MUST NOT independently implement competing versions of the same authoritative behavior.
- **Applicability:** Authorization, conversation management, context assembly, execution acceptance, lifecycle transitions and provider-selection policies.
- **Rationale:** Prevent inconsistent behavior and maintenance overhead caused by duplicated business logic (SYS-FR-048, SYS-FR-082, SYS-FR-086, SYS-QA-055, SYS-QA-091).
- **Allocation:** Domain behavior, application services and component responsibility definitions.
- **Verification:** Review representative cross-component use cases and verify that common authoritative behavior is applied consistently through its allocated ownership boundary.

Conversational and standalone inference use unified execution coordination for shared behavior (SYS-FR-082); preserve their distinct persistence and ingestion lifecycle. Complementary enforcement is permitted and required, including application authorization and persistence owner constraints, not competing business logic.

#### SYS-QA-096 — Explicit and typed component contracts

- **Requirement:** Mimir MUST define explicit, consistently represented contracts for architecturally significant component interactions. Interface inputs, outputs, failure outcomes and applicable ownership semantics MUST be sufficiently specified to prevent callers from depending on undocumented implementation behavior.
- **Applicability:** Public interfaces, internal component boundaries, provider adapters and persistence interfaces.
- **Rationale:** Improve comprehensibility and reduce ambiguity when components are implemented or maintained independently (SYS-FR-030, SYS-FR-063, SYS-FR-104–SYS-FR-105, SYS-FR-121, SYS-QA-093).
- **Allocation:** Interface architecture and backend SDD.
- **Verification:** Review interface definitions, type declarations, contract validation and representative interactions for undocumented dependencies and incompatible assumptions.

For the preferred Python backend retain strong typing and explicit domain representations; avoid unstructured mappings, uncontrolled use of Any, infrastructure-specific SDK objects and undocumented behavior crossing architectural boundaries. Exact typing conventions, exception rules, boundary models and tools remain downstream design decisions.

#### SYS-QA-097 — Explicit behavioral and lifecycle representation

- **Requirement:** Mimir MUST represent architecturally significant workflow states, lifecycle transitions, error outcomes and side-effect boundaries explicitly and consistently. Such behavior MUST NOT depend on undocumented combinations of flags, incidental execution order or implicit control flow.
- **Applicability:** Execution management, background processing, authentication, provider authorization and recovery workflows.
- **Rationale:** Improve the maintainability of complex stateful behavior and reduce the likelihood of invalid transitions (SYS-FR-068–SYS-FR-070, SYS-FR-086, SYS-FR-095–SYS-FR-103, SYS-QA-048–SYS-QA-050, SYS-QA-061–SYS-QA-066).
- **Allocation:** Domain behavior, execution architecture and backend SDD.
- **Verification:** Review lifecycle definitions and their implementations; verify that permitted transitions, failure states and prohibited transitions are identifiable and consistently enforced.

#### SYS-QA-098 — Consistent software organization and coding conventions

- **Requirement:** Mimir MUST establish consistent software organization, naming conventions and language-appropriate coding standards. Backend production behavior MUST follow the approved object-oriented, composition-first design conventions, with appropriately scoped classes, methods and explicitly justified exceptions.
- **Applicability:** Production code, package organization, shared libraries and supporting engineering artifacts.
- **Rationale:** Improve code navigability and maintain consistent implementation quality across human and agent contributors (SYS-QA-091, SYS-QA-094, SYS-QA-096).
- **Allocation:** Backend SDD, coding standards and architectural conformance framework.
- **Verification:** Review source organization and representative classes against approved design and coding conventions, including explicit SRP compliance under SYS-QA-091; apply reproducible formatting, linting and static-analysis checks.

Object-oriented design means cohesive responsibility-bearing classes and methods, explicit injected collaborators and appropriate domain representations, not merely wrapping procedural business logic in classes. Allow appropriately scoped pure helpers, framework callbacks, entry points and idiomatic test functions/fixtures where justified; do not create artificial object hierarchies merely to avoid functions. Avoid global service locators, unrelated methods in utility/god classes, unstructured shared mutable dictionaries and procedural modules that mix core business workflows. Specific conventions, examples and exceptions belong in the backend SDD and coding standards; no mandate for a particular file size, class size or count of methods.

#### SYS-QA-099 — Localized and understandable change impact

- **Requirement:** Mimir MUST support localized maintenance changes within defined component boundaries. The architectural dependencies, affected interfaces and implementation impact of a proposed change MUST be identifiable before unrelated components are modified.
- **Applicability:** Defect corrections, component enhancements, dependency updates and internal refactoring.
- **Rationale:** Reduce regression risk, unnecessary code changes and the amount of context required for individual maintenance tasks (D00-07, D00-08, SYS-QA-091–SYS-QA-096).
- **Allocation:** Component decomposition, dependency model and implementation governance.
- **Verification:** Evaluate representative maintenance scenarios and identify their affected components, contracts and verification obligations before implementation.

Shared invariants and interfaces may legitimately require changes across multiple components; identify that impact and follow applicable design and implementation change control.

#### SYS-QA-100 — Proportionate complexity and justified abstraction

- **Requirement:** Mimir MUST limit architectural and implementation complexity to that justified by approved requirements, identified change boundaries and maintainability needs. New abstractions, frameworks and design patterns MUST have a demonstrable architectural or implementation purpose.
- **Applicability:** Component design, code structure, third-party integrations and reusable abstractions.
- **Rationale:** Avoid both unstructured implementations and unnecessary overengineering (D01-23–D01-24, SYS-QA-091–SYS-QA-094).
- **Allocation:** Software design and architectural review.
- **Verification:** Review significant abstractions and new dependencies against their documented responsibilities, supported use cases and simpler alternatives.

Avoid both oversized procedural modules/unrelated classes, duplicated workflows and uncontrolled dependencies, and speculative plugin frameworks, deep inheritance, excessive indirection or purposeless abstraction. Pattern candidates for deliberate selection in Sections 5–6 and the backend SDD:

| Candidate pattern/principle | Potential application |
|---|---|
| Adapter | Encapsulate Ollama, hosted inference and Mem0 integrations. |
| Repository | Encapsulate canonical persistence access. |
| Strategy | Independently variable context allocation, model selection and other policies. |
| Composition root | Construct components and establish dependencies. |
| State machine | Enforce approved execution, job and lifecycle transitions. |
| Application service | Coordinate use cases and transaction boundaries. |
| Value object | Resource identities, configuration values and domain representations. |
| Dependency inversion | Keep core behavior independent of concrete infrastructure implementations. |

These are illustrative, not a mandate to apply every pattern to every component or to implement speculative framework infrastructure.

#### SYS-QA-101 — Maintainable configuration ownership

- **Requirement:** Mimir MUST establish explicit ownership and consistent representation of application, component and deployment configuration. Configuration values MUST be discoverable, validated and documented, with defined defaults, lifecycle behavior and precedence where applicable.
- **Applicability:** Deployment configuration, application policies, workload configuration and provider integration settings.
- **Rationale:** Prevent configuration drift, scattered hardcoded behavior and inconsistent operational assumptions (SYS-FR-039–SYS-FR-042, SYS-FR-089, SYS-FR-142–SYS-FR-145).
- **Allocation:** Configuration architecture, deployment design and backend SDD.
- **Verification:** Review configuration ownership, validation and representative configuration changes; verify that equivalent settings do not have competing authoritative definitions.

Illustrative ownership: deployment administration owns network/storage configuration; infrastructure and workload configuration own local model resource provisioning; provider connection management owns individual connection configuration; account and inference configuration own personal model preferences; context management owns context allocation policy; execution management owns execution/retry policy. Preserve deployment/user scope, accepted execution configuration integrity and secret protection (SYS-FR-089, SYS-FR-143, SYS-QA-079–SYS-QA-080). No centralized configuration service or dynamic reload is required.

#### SYS-QA-102 — Reproducible dependency and toolchain management

- **Requirement:** Mimir MUST maintain reproducible, version-controlled management of its software dependencies, engineering toolchain and build configuration. Dependency changes MUST be identifiable, reviewable and evaluated for their effects on applicable interfaces and supported environments.
- **Applicability:** Application dependencies, build tools, quality tools, integration libraries and deployment dependencies.
- **Rationale:** Reduce environment inconsistencies, unexpected dependency behavior and maintenance complexity (SYS-FR-138–SYS-FR-141, SYS-QA-070).
- **Allocation:** Technology architecture, development environment and build governance.
- **Verification:** Reproduce supported environments from version-controlled definitions; verify dependency-lock consistency and exercise representative reviewed dependency upgrades.

Historical/preferred candidates for downstream review: uv and uv.lock for Python environment/dependency management, Ruff for lint/format, mypy or another approved strict type checker, pytest for Python verification, Flyway for relational migrations. No new technology/toolchain selection or change to already governed implementation tools is authorized here. Preserve reviewed forward-only migration preference and dependency change controls.

#### SYS-QA-103 — Maintainable authoritative design artifacts

- **Requirement:** Mimir MUST maintain authoritative architectural, software design, interface and configuration documentation that is version-controlled, internally consistent and traceable to approved requirements. Significant implementation decisions and changes MUST be reflected in the applicable authoritative artifacts.
- **Applicability:** SAD, SDDs, interface contracts, architecture decisions, configuration specifications and component documentation.
- **Rationale:** Prevent design drift and competing sources of architectural authority (D00-03–D00-06, D00-08, D01-03, D01-06).
- **Allocation:** Design governance and architectural conformance framework.
- **Verification:** Review requirement mappings, document references, implementation alignment and decision records for representative architectural changes.

Preserve Section 0 authority, normative conventions and change control. Documentation specifies the approved design; implementation alone cannot redefine it.

#### SYS-QA-104 — Agent-oriented architectural discoverability

- **Requirement:** Mimir MUST organize architectural specifications, implementation artifacts and traceability information so that an implementation or review agent can discover the responsibilities, interfaces, dependencies, requirements, constraints and verification obligations relevant to a bounded assignment without requiring indiscriminate retrieval of unrelated project information.
- **Applicability:** Design documentation, source organization, implementation task specifications and evidence mappings.
- **Rationale:** Improve agentic development efficiency, reduce unnecessary context consumption and reduce architectural misinterpretation (D00-01, D00-03, D00-05, D00-07–D00-08, Section 3.1 owner-directed development-efficiency follow-up).
- **Allocation:** Backend SDD, documentation architecture and implementation governance.
- **Verification:** Evaluate representative task assignments using scoped document and source retrieval; verify that relevant authoritative information is discoverable without omitting required constraints or dependent behavior.

Preferred progressive retrieval flow: assigned task and applicable requirement identifiers -> component specification, responsibility/non-responsibility, dependencies, interfaces and invariants -> relevant source and applicable shared SAD/SDD constraints -> impacted verification and review evidence. Expand scope of context for uncertainty, shared interfaces, security, persistence or core execution invariants. This is not authorization to omit required context, weaken verification or independently broaden implementation scope. Detailed prompts, indexing/traceability, test selection and measurement remain downstream review inputs.

#### SYS-QA-105 — Controlled refactoring and technical debt management

- **Requirement:** Mimir MUST support controlled refactoring and explicit management of identified technical debt and architectural deficiencies. Maintenance changes MUST preserve approved externally observable behavior and architectural invariants unless an authorized design change establishes otherwise.
- **Applicability:** Internal restructuring, defect correction, architectural remediation and implementation quality improvements.
- **Rationale:** Prevent gradual architectural degradation while allowing implementation improvements over time (D00-07, D00-10, SYS-QA-091–SYS-QA-093, SYS-QA-099).
- **Allocation:** Software maintenance governance and architectural review.
- **Verification:** Review refactoring scope, identified technical debt, affected requirements, behavioral preservation evidence and approved dispositions of architectural deviations.

Proposed finding dispositions for detailed governance review: corrected within authorized scope; explicitly deferred with rationale and follow-up responsibility if eligible under approved governance; design change required with owner approval; rejected after documented investigation. No silent workarounds, unrelated refactors, unauthorized deviations, or bypass of blocking findings and mandatory approval gates.

#### SYS-QA-106 — Enforceable architectural conformance

- **Requirement:** Mimir MUST establish an independently reviewable architectural conformance mechanism capable of identifying implementation deviations from approved component responsibilities, dependency relationships, interface contracts and architectural invariants. Objectively verifiable architectural constraints MUST be suitable for automated enforcement where practical.
- **Applicability:** All architecturally significant implementation and maintenance changes.
- **Rationale:** Prevent progressive divergence between intended architecture and implemented system, including violation of SRP (D00-10, SYS-QA-071, SYS-QA-090–SYS-QA-093, SYS-QA-098, SYS-QA-103).
- **Allocation:** Architectural review agent, independent implementation review and automated architectural verification.
- **Verification:** Review representative implementation changes against the approved design, including explicit SRP assessment of affected components, significant modules/classes, responsibilities and dependencies under SYS-QA-091. Exercise automated checks for applicable prohibited dependencies, contract violations and other objectively verifiable architectural constraints.

#### 3.7 architectural review and fitness verification

Distinguish implementation (realize bounded assigned capability), architectural review (conformance to SAD and SDD, including explicit SRP), and independent PR review (implementation correctness, security, regression risk, quality and actual verification evidence). Preserve explicit human merge authorization and approved independent review and stop boundaries. These responsibilities are distinct, not a requirement for multiple new agent invocations for every minor change. Determine coordinated, targeted and non-redundant review invocation, evidence reuse and escalation in Section 13; do not change existing gates here.

Prefer repeatable architectural fitness functions where an approved invariant lends itself to objective checks. Potential examples for downstream review:

| Invariant | Candidate verification mechanism |
|---|---|
| Transport handlers do not directly access persistence implementation. | Package/import dependency checks. |
| Provider SDKs are encapsulated within allocated integration boundaries. | Import-boundary checks. |
| No prohibited cyclic component dependencies. | Dependency graph analysis. |
| Public interface contract compatibility. | Schema validation and contract comparison against approved baseline. |
| Applied migration history immutability where approved. | Migration history/checksum checks. |
| Requirement identities and references. | Document/traceability validation. |
| Explicitly typed production boundaries. | Static type checks. |
| Single Responsibility Principle and semantic responsibility cohesion. | Independent architectural judgment against explicit responsibility and non-responsibility specifications; structural fitness checks support but cannot by themselves establish SRP. |

The actual fitness functions, applicable components, constraints, gates and review severity/disposition rules remain for Section 13 and backend SDD/implementation governance review. Avoid arbitrary maximum class, file or method sizes as proof of SRP or maintainability.

#### 3.7 maintainability characterization and illustrative scenarios

Candidate baseline indicators for later review: architectural conformance violations, dependency cycles, change footprint relative to authorized responsibility, repeated review findings, time to locate applicable design/source, agent context and token usage per comparable task, review/correction cycles, escaped maintenance regressions and outstanding architectural debt. Evaluate trends and comparable tasks, not isolated absolute counts. No numerical threshold, token budget or new CI policy is authorized by this section. Carry forward Section 3.1 development-efficiency measurement and targeted verification review in Sections 3.9, 3.13, 13 and backend SDD/implementation governance.

| Representative maintenance scenario | Expected architectural impact |
|---|---|
| Correct a context budgeting calculation. | Context management and affected policies/tests; no unrelated persistence or provider authentication changes. |
| Correct a conversation version conflict. | Allocated conversation management, persistence and concurrency behavior. |
| Upgrade a remote provider SDK. | Relevant inference adapter and applicable provider compatibility verification. |
| Modify an execution retry policy. | Authorized execution policy, lifecycle handling and relevant verification. |
| Correct memory ingestion defect. | Managed-memory integration and ingestion coordination; no unrelated redesign of canonical conversation archive. |
| Add a supported configuration value. | Owning component, configuration definition and applicable diagnostic behavior. |
| Identify prohibited dependency or unrelated responsibility in existing implementation. | Architectural finding and explicitly scoped remediation or governance escalation. |

These scenarios elaborate SYS-QA-091–SYS-QA-106; they do not authorize particular refactors, new capabilities, provider integrations or exact component boundaries.

#### 3.7 downstream decisions

| Concern | Assigned design boundary |
|---|---|
| Modular monolithic strategy and component inventory, explicit responsibilities/non-responsibilities and SRP allocation | Sections 5.1–5.4, 5.6–5.7 and backend SDD. |
| Permitted dependencies, component interfaces and justified architectural patterns | Sections 5.5–5.7, 6 and backend SDD. |
| Technology and toolchain selection | Section 9 and backend SDD/implementation governance. |
| Component replacement and extension mechanisms | Sections 3.8, 12. |
| Package hierarchy, class/module responsibility mapping, cohesive method design, composition, typing and coding standards | Backend SDD. |
| Context retrieval, traceability, scoped task specifications and efficient agent handoff | Sections 3.9, 3.13, 13 and backend SDD/implementation governance. |
| Architectural review agent responsibilities, explicit SRP review, automated architectural fitness functions, findings and evidence | Section 13 and backend SDD/implementation governance. |

All sixteen requirements SYS-QA-091–SYS-QA-106 are owner-approved. At the owner's explicit direction, SRP is made normative within SYS-QA-091 and explicitly included in SYS-QA-098 and SYS-QA-106 verification; it applies to both architectural component design and backend production code, not simply to a coding style checklist. Exact component layouts, patterns, technologies and review procedures remain subject to downstream approval. The existing codebase has not been newly assessed or modified; the planned design-to-implementation gap analysis follows completed SAD and SDD approval. Preserve approved Sections 1–2, Sections 3.1–3.6 and D01-25.

Proceed to Section 3.8 — Modifiability and extensibility, using SYS-QA-107 as the next unassigned quality identifier.

### 3.8 Modifiability and extensibility

**Status:** Owner-approved (2026-12-24), SYS-QA-107–SYS-QA-121. Detailed extension boundaries, contracts, capability representations, compatibility and migration mechanisms, technology selections and verification evidence remain pending downstream architecture and design.

#### 3.8 scope and extension strategy

Mimir is intended to evolve as an extensible personal AI assistant without tying accumulated personal information permanently to an individual inference runtime, external model service, managed-memory framework or host. Preserve independently replaceable inference and managed-memory boundaries (D01-23), first-class local and remote workload placement (D01-10–D01-14), foundational ownership and credential isolation, canonical conversation and execution behavior, the non-destructive V1 lifecycle (D01-25), and minimal single-host deployment (D01-22, D01-24). Future agent harness and skills remain deferred (D01-09, D01-20).

Retain the original architecture's inference adapters, model capability registry, complete encapsulated Mem0 lifecycle, consistent embeddings, shared canonical backend interface, and replaceable in-process event distribution and worker coordination boundaries. Extend these principles to first-class remote inference, independent user-owned authorization, controlled state evolution and future product capabilities. Historic technology choices and future reference designs are reconciliation inputs rather than new approvals.

| Type of architectural change | Expected approach |
|---|---|
| Technology substitution | Replace a compatible integration while preserving its allocated responsibilities; verify supported behavior and state compatibility. |
| Capability extension | Introduce approved functionality through deliberate component and interface changes while preserving applicable invariants. |
| Architectural evolution | Change realization or deployment of capabilities as operating requirements evolve; assess actual new constraints and authorize significant architectural changes. |

Conceptually, independently developed clients interact through a canonical backend interface. The Mimir application core owns identity and authorization, canonical conversation behavior, working-context management and execution coordination. Inferencing, complete managed-memory lifecycle, canonical persistence and runtime coordination have distinct allocated boundaries. Preserve the explicit Single Responsibility Principle (SYS-QA-091) and approved dependency and composition constraints from Section 3.7. These boundaries are conceptual; the final component inventory, dependencies and package structure remain for Sections 5–6 and the backend SDD.

Distinguish inference integration replacement (primarily interfaces, model capabilities and authorization) from managed-memory replacement (also authoritative provider-owned persistent information and semantic compatibility). No generalized plugin or migration framework is required by this distinction.

#### SYS-QA-107 — Deliberate architectural extension boundaries

- **Requirement:** Mimir MUST establish explicit architectural boundaries for approved technology substitution, capability extension and internal implementation evolution. Extensions MUST preserve applicable ownership, authorization, data integrity and lifecycle invariants unless an authorized architectural decision explicitly changes them.
- **Applicability:** System components, interfaces, external integrations and future architectural evolution.
- **Rationale:** Enable deliberate evolution without allowing individual extensions to compromise foundational architectural guarantees (D01-23–D01-25, SYS-QA-055, SYS-QA-072, SYS-QA-091–SYS-QA-095).
- **Allocation:** System decomposition, interface architecture and architectural evolution.
- **Verification:** Review representative extension scenarios against approved component responsibilities, dependency relationships, interfaces and system invariants.

Apply the Open-Closed Principle selectively at genuine, approved architectural extension boundaries: stable application behavior should accommodate compatible additions without repeated modifications to unrelated core policies. Do not require speculative abstractions for every possible future change.

#### SYS-QA-108 — Independent inference-provider substitution

- **Requirement:** Mimir MUST support the integration and substitution of compatible local and remote inference providers through the approved provider-neutral inference boundary. Provider-specific implementation details MUST NOT require fundamental changes to the canonical conversation archive, managed-memory subsystem, context management or client contracts.
- **Applicability:** Local inference runtimes and remote inference-provider integrations.
- **Rationale:** Prevent Mimir from becoming permanently dependent on a particular LLM runtime or external service (D01-12–D01-14, D01-23, SYS-FR-030–SYS-FR-033, SYS-FR-041).
- **Allocation:** Inference integration architecture and provider adapters.
- **Verification:** Demonstrate approved inference behavior through supported local and remote integrations, using the same application execution and context-management boundaries; evaluate substitution against the defined provider contract.

Adding a compatible remote provider should primarily affect its adapter, supported authorization, model/capability configuration and applicable verification rather than require a redesign of canonical conversation management. Preserve approved provider selection, workload configuration and no-automatic-fallback behavior; no promise of seamless support for arbitrary provider capabilities.

#### SYS-QA-109 — Extensible model capability representation

- **Requirement:** Mimir MUST represent relevant model and provider capabilities independently of concrete provider implementations. Additional models with differing supported capabilities and limitations MUST be integrable without misrepresenting unsupported behavior or embedding provider-specific conditionals throughout unrelated application components.
- **Applicability:** Model discovery, capability validation, context budgeting, inference configuration and normalized execution behavior.
- **Rationale:** Accommodate an evolving model ecosystem without making the application core increasingly provider-specific (SYS-FR-038–SYS-FR-040, SYS-FR-044–SYS-FR-047, SYS-FR-055, SYS-QA-093, SYS-QA-096).
- **Allocation:** Model registry, inference integration and context management.
- **Verification:** Exercise models with differing context capacities, supported generation controls and execution capabilities; verify correct capability interpretation and rejection of unsupported configurations.

Provider neutrality does not imply identical capabilities. Represent context/output capacity, supported generation controls, applicable token-counting strategies, streaming/cancellation behavior and reliably available usage information according to validated model/provider semantics. Future tool execution is separately deferred; no unsupported capability shall be represented as available.

#### SYS-QA-110 — Extensible provider authorization mechanisms

- **Requirement:** Mimir MUST support independent evolution of remote inference-provider authorization mechanisms without coupling canonical Mimir authentication or user identity to an individual external provider. Additional authorization mechanisms MUST preserve user-owned credentials, entitlement isolation and applicable credential lifecycle policies.
- **Applicability:** API-key-based connections, subscription-backed connections and future supported remote authorization mechanisms.
- **Rationale:** Accommodate changes in remote provider access and billing arrangements without redesigning Mimir identities or application authentication (D01-12–D01-13, SYS-FR-002, SYS-FR-013, SYS-FR-034–SYS-FR-037, SYS-QA-079).
- **Allocation:** Provider connection management and security architecture.
- **Verification:** Exercise distinct supported authorization mechanisms and credential replacement scenarios; verify that each remains independently associated with the correct Mimir owner.

Maintain independent Mimir identity and independently owner-authorized external provider connections. Subscription-backed authorization remains subject to approved SYS-FR-034 feasibility, eligibility and provider-supported integration; independent usage-based remote inference remains required under SYS-FR-035. No shared entitlement, new Mimir identity for each provider, or automatic fallback is authorized.

#### SYS-QA-111 — Independent model workload evolution

- **Requirement:** Mimir MUST support independent changes to conversational inference, managed-memory generation and embedding configurations without introducing unintended changes to other workload configurations, provider authorizations or existing persistent information. Approved changes MUST preserve the integrity of previously accepted execution configurations.
- **Applicability:** Model selection, default configuration, provider changes and workload placement.
- **Rationale:** Permit different model workloads to evolve according to hardware availability, cost, quality and operational requirements (SYS-FR-039–SYS-FR-043, SYS-FR-071, SYS-FR-075, SYS-FR-089).
- **Allocation:** Model configuration, inference integration, managed-memory integration and execution management.
- **Verification:** Change one workload configuration and verify that unrelated workloads retain their assigned configuration; verify preservation of accepted execution identity and configuration.

An interactive model may move from remote to local or between compatible providers independently of memory-generation or embedding changes. Memory generation may change to a separately authorized supported model subject to provider feasibility. Embedding changes require compatibility handling under SYS-FR-075 and SYS-QA-114. No retroactive alteration of accepted work, hidden credential substitution or automatic reindexing solely because a conversational model changed.

#### SYS-QA-112 — Independent managed-memory provider substitution

- **Requirement:** Mimir MUST encapsulate the complete managed-memory lifecycle behind its approved provider-neutral memory boundary. Replacement of a compatible managed-memory provider MUST NOT require fundamental redesign of canonical conversation management, application execution coordination, working-context assembly or public client contracts.
- **Applicability:** Memory extraction, consolidation, persistence, indexing, retrieval, browsing and supported lifecycle operations.
- **Rationale:** Preserve independence from Mem0 and permit adoption of another framework or a future Mimir-owned implementation (D01-17, D01-23, SYS-FR-063–SYS-FR-066, SYS-FR-076, SYS-FR-081, SYS-QA-065, SYS-QA-078).
- **Allocation:** Managed-memory architecture and provider integration.
- **Verification:** Review and exercise the provider-neutral memory contract using representative compatible implementations or controlled substitutes; verify that application behavior does not depend on Mem0-specific representations or algorithms.

Application services coordinate eligible committed-turn ingestion, authorized context retrieval and approved memory browsing/maintenance; the selected provider owns extraction, consolidation, persistent records, indexing and retrieval realization within the encapsulated boundary. Do not create a competing application-owned canonical memory engine or duplicate provider internals. Mem0 remains the selected initial memory-provider direction under D01-17, subject to required compatibility/feasibility verification; a substitute implementation is not an authorization to ship additional production providers in V1.

#### SYS-QA-113 — Controlled managed-memory state evolution

- **Requirement:** Mimir MUST establish controlled migration and recovery boundaries for changes affecting authoritative managed-memory state. Supported provider replacement or storage migration MUST preserve user ownership, recoverability and applicable memory lifecycle obligations, subject to validated source and target compatibility.
- **Applicability:** Managed-memory provider replacement, provider storage changes, upgrades and migration.
- **Rationale:** Prevent long-term personal memory accumulation from becoming an unrecoverable dependency on a particular technology (D01-23, SYS-FR-065, SYS-FR-081, SYS-FR-130–SYS-FR-137, SYS-QA-069–SYS-QA-070).
- **Allocation:** Managed-memory integration, data architecture and operational lifecycle.
- **Verification:** Exercise coordinated provider-state backup and restoration, controlled enumeration of current managed memories and migration for approved supported source/target combinations; verify ownership preservation and explicitly report unsupported or incompatible representations.

Software-interface substitution and state portability are separate concerns. Preserve SYS-FR-081: complete controlled enumeration of current provider-visible records or explicit failure, coordinated recoverability, and validation of supported source/target migration combinations. Provider-specific internal consolidation history, identifiers or metadata may not transfer identically to a different framework; assess and explicitly resolve any compatibility limitation rather than silently losing authoritative information. Do not promise universal lossless migration of provider internals, reconstruct memory by automatically replaying canonical conversation history, or create parallel competing authoritative memory stores. Preserve non-destructive lifecycle obligations under D01-25.

#### SYS-QA-114 — Controlled embedding and index evolution

- **Requirement:** Mimir MUST support controlled evolution of embedding configurations and associated semantic indexes without silently mixing incompatible representations or altering authoritative conversation history. Supported embedding or index migration MUST preserve applicable managed-memory ownership and recoverability guarantees.
- **Applicability:** Embedding model changes, vector representations, index configurations and provider-managed retrieval infrastructure.
- **Rationale:** Permit adoption of improved embedding models and retrieval infrastructure without binding accumulated personal knowledge to a single embedding technology (SYS-FR-042, SYS-FR-075, SYS-FR-081, SYS-QA-067, SYS-QA-070).
- **Allocation:** Managed-memory integration, embedding architecture and data lifecycle.
- **Verification:** Exercise compatible and incompatible embedding configurations and a supported controlled index migration; verify rejection of incompatible representations and continued owner-scoped retrieval.

Preserve the provider's authority over indexing and retrieval. Changing an embedding model may require regenerating vectors for existing provider-visible memories and constructing a compatible index through a validated supported migration; distinguish this from re-extracting memories from historical conversations. A changed memory-generation model affects future provider-managed processing and need not trigger embedding migration. Qwen3-Embedding-4B and Qdrant remain historical candidates for technology review, not newly approved selections or a mandate for interchangeable arbitrary vector stores. Enforce compatibility beyond vector dimensions as in SYS-QA-067.

#### SYS-QA-115 — Independent client extensibility

- **Requirement:** Mimir MUST preserve a canonical client-facing interface through which independently developed client applications can access approved system capabilities. Introducing or replacing a client MUST NOT require duplicating canonical application behavior or granting clients direct access to internal persistence and AI provider infrastructure.
- **Applicability:** CLI/TUI, future web applications and future supported client interfaces.
- **Rationale:** Enable independent client development while maintaining consistent system behavior (D01-19, SYS-FR-104–SYS-FR-105, SYS-QA-093).
- **Allocation:** Client interface and system integration architecture.
- **Verification:** Demonstrate equivalent representative system interactions through independently implemented or simulated client consumers using the canonical interface.

Preserve backend independence from actual CLI/TUI implementation and web application deferral under D01-19–D01-20. A supported provider authorization handoff remains subject to SYS-FR-104 and provider trust constraints, not a bypass of the canonical inference and persistence boundaries.

#### SYS-QA-116 — Controlled interface and contract evolution

- **Requirement:** Mimir MUST establish explicit compatibility and change-control policies for authoritative public interfaces and architecturally significant internal contracts. Interface evolution MUST preserve approved compatibility guarantees or introduce explicitly authorized and discoverable incompatible changes.
- **Applicability:** Public API contracts, streaming event contracts, internal provider interfaces and other significant component boundaries.
- **Rationale:** Allow independently evolving components and clients without silent interface incompatibilities (SYS-FR-104–SYS-FR-105, SYS-QA-096, SYS-QA-103).
- **Allocation:** Integration architecture, contract governance and architectural conformance.
- **Verification:** Compare representative interface changes against approved compatibility policies; exercise compatible and incompatible consumers and verify explicit compatibility handling.

Prefer backward-compatible additions where practical; no mandate for indefinite support of all historical API versions. Exact versioning, compatibility windows, change classification and migration/consumer handling remain for Section 6.8 and downstream contracts and governance. Do not silently amend approved public contract behavior or independently redefine canonical interface authority.

#### SYS-QA-117 — Evolvable persistent information representations

- **Requirement:** Mimir MUST support controlled evolution of application-owned persistent representations and schemas while preserving applicable authoritative information, ownership relationships, lifecycle semantics and compatibility obligations. Changes to physical persistence representations MUST NOT unnecessarily propagate through unrelated application components or public contracts.
- **Applicability:** Relational schemas, persistence mappings, execution records and supported data migrations.
- **Rationale:** Permit long-term evolution of the information architecture without sacrificing historical integrity or coupling application behavior to physical storage layouts (SYS-FR-137, SYS-FR-141, SYS-QA-055–SYS-QA-062, SYS-QA-068–SYS-QA-071).
- **Allocation:** Data architecture, persistence integration and migration management.
- **Verification:** Exercise representative supported schema changes and migration paths; verify preservation of authoritative history, applicable constraints and affected application behavior.

Encapsulate persistence-specific concerns while using selected database mechanisms to fulfill approved transaction, integrity and owner-isolation obligations. No requirement for universal relational database interchangeability or least-common-denominator persistence abstraction. Forward-only migration preference and ACID, transaction, RLS/role and pool-context follow-ups remain for downstream review.

#### SYS-QA-118 — Evolution-compatible deployment and coordination architecture

- **Requirement:** Mimir MUST maintain explicit boundaries between canonical persistence, runtime coordination, execution workers, provider integrations and client observation that permit future changes to execution placement and deployment topology without requiring fundamental redesign of user identity, authoritative data ownership or client contracts.
- **Applicability:** Execution architecture, asynchronous processing, event distribution and supported deployment configurations.
- **Rationale:** Preserve a path from the initial single-host deployment toward more capable self-hosted or potentially hosted configurations (D01-10, D01-22–D01-24, SYS-FR-082, SYS-FR-090, SYS-FR-094, SYS-FR-098, SYS-QA-039).
- **Allocation:** System decomposition, deployment architecture and architectural evolution.
- **Verification:** Review representative future deployment scenarios and identify the components, mechanisms and additional requirements that would change while preserving applicable canonical boundaries.

This extends the SYS-QA-039 evolution-compatible concurrency boundary without expanding V1. Possible later transitions include in-process event distribution to broker-backed mechanisms, local to distributed worker coordination, dedicated inference hardware, multi-host or cloud deployment and separately approved network-accessible ingress. Such changes may be substantial and require separate security, availability, data and deployment design approval; do not claim they are simple configuration changes, or require their implementation for V1.

#### SYS-QA-119 — Architectural accommodation of future agentic capabilities

- **Requirement:** Mimir MUST preserve architectural boundaries between user interaction, context assembly, model inference, execution coordination, authorization and managed memory that permit future agentic orchestration capabilities to be introduced through explicitly approved architectural extensions. V1 MUST NOT introduce speculative agentic execution infrastructure solely to accommodate deferred functionality.
- **Applicability:** Application coordination, inference, context management, identity and memory integration.
- **Rationale:** Support the long-term vision of an extensible personal AI assistant without prematurely expanding V1 scope (D01-09, D01-20, D01-23–D01-24, SYS-QA-085, SYS-QA-091, SYS-QA-100).
- **Allocation:** System decomposition and architectural evolution.
- **Verification:** Review conceptual future agent-harness integration scenarios against the approved V1 boundaries and verify that no deferred execution capability has been introduced without authorization.

A future harness might coordinate separately authorized inference, context, memory and execution capabilities using new orchestration responsibilities. This is an illustrative evolution objective, not an approved harness design or authority to invoke tools. No generalized agent orchestration, skill discovery/loading, tool APIs, MCP integration, plugin marketplace, planning engine, autonomous multi-agent coordination, agentic permissions/sandbox or speculative skill interface is a V1 obligation. Establish any such capabilities through separate future functional, security and architectural approval.

#### SYS-QA-120 — Controlled extension integration and activation

- **Requirement:** Mimir MUST integrate approved replaceable components and capability extensions through explicitly defined construction, configuration and activation boundaries. Incompatible or unauthorized extensions MUST NOT be silently activated, and component changes MUST preserve applicable execution and security lifecycle constraints.
- **Applicability:** Provider adapters, replaceable policies, supported integration components and future approved extensions.
- **Rationale:** Allow orderly component evolution without uncontrolled dependency discovery, configuration changes or execution behavior (SYS-FR-040, SYS-FR-089, SYS-FR-101–SYS-FR-103, SYS-FR-142, SYS-QA-094, SYS-QA-101).
- **Allocation:** Component composition, configuration architecture and architectural evolution.
- **Verification:** Exercise supported and incompatible component configurations and verify controlled activation, explicit compatibility failures and preservation of existing execution obligations.

Prefer ordinary reviewed code integration, explicit registration/composition and validated deployment configuration. A controlled restart or maintenance procedure may be appropriate for infrastructure replacement. No dynamic runtime plugin loading, arbitrary user-installed executable modules or hot-swapping is required. Preserve accepted configurations and safe lifecycle/reconciliation behavior rather than substituting work after activation.

#### SYS-QA-121 — Extension compatibility and conformance verification

- **Requirement:** Mimir MUST establish verifiable compatibility criteria for architecturally significant technology substitutions and capability extensions. Proposed extensions MUST be evaluated against applicable interface contracts, functional requirements, security boundaries, information lifecycle obligations and architectural invariants before being accepted as supported capabilities.
- **Applicability:** New or replacement providers, models, client integrations, persistence mechanisms and significant architectural extensions.
- **Rationale:** Prevent an extensible architecture from becoming a mechanism for introducing incompatible or unapproved behavior (SYS-QA-071, SYS-QA-078, SYS-QA-090, SYS-QA-106).
- **Allocation:** Technology selection, architectural conformance and verification framework.
- **Verification:** Exercise applicable compatibility scenarios using deterministic substitutes and selected real integrations where actual provider or technology behavior must be established; perform independent architectural review.

Matching interface signatures alone is insufficient; e.g., a memory provider that fails owner isolation cannot be approved merely because its search operation has the expected signature. Evaluate actual approved behavior, ownership, capability, persistence and lifecycle constraints; report limitations and unresolved feasibility explicitly. Preserve targeted risk-based verification, real-enforcement evidence, independent review and human approval under Sections 3.1–3.7 and Section 13.

#### 3.8 V1 extension strategy and illustrative verification

| Extension area | V1 obligation/boundary | Candidate later evolution (not authorized) |
|---|---|---|
| Local inference | Operational compatible runtime and provider-neutral inference boundary. | Additional runtimes. |
| Remote inference | Supported usage-based integration; subscription-backed feasibility and support conditional on SYS-FR-034. | Additional provider/authorization integrations. |
| Model configuration | Independent approved workloads and capability validation. | Additional model classes and controls. |
| Managed memory | Mem0 behind complete provider-neutral managed-memory boundary, subject to validated feasibility. | Alternative framework or Mimir-owned implementation. |
| Memory portability | Coordinated backup/restore, controlled current-memory enumeration and validated supported migration obligations. | Additional approved migration paths. |
| Embeddings | Compatible generation/retrieval and controlled supported index evolution. | Other embedding models and storage changes. |
| Clients | Canonical backend interface, independently verifiable. | Additional separately designed clients. |
| Runtime coordination | Simple single-host realization with explicit ownership and observation boundaries. | Distributed workers or event infrastructure. |
| Deployment | Simple self-hosted single host and loopback-only inbound access. | Separately approved networked/cloud deployment. |
| Agentic functionality | No harness or skill-execution framework. | Separately designed and approved agentic capabilities. |

| Representative scenario (not exhaustive) | Expected result |
|---|---|
| Add a compatible inference adapter. | Reuse canonical execution and context boundaries. |
| Select a different conversational model. | Existing conversations and managed memories remain available subject to applicable configuration and capability constraints. |
| Replace external provider credentials. | Canonical Mimir identity and ownership unchanged; preserve authorization lifecycle. |
| Configure unsupported model capabilities. | Explicit validation failure or documented limitation. |
| Substitute a controlled compatible memory implementation. | No Mem0-specific behavior required by application components. |
| Migrate supported memory provider configuration. | Validate owner isolation, recoverability and lifecycle behavior. |
| Change embedding configuration incompatibly. | Prevent incompatible mixing without authorized migration. |
| Introduce incompatible public contract change. | Identify and resolve through approved compatibility governance. |
| Evaluate future distributed execution. | Identify affected coordination boundaries and additional architecture needs. |
| Evaluate a future agent harness. | Identify candidate integration boundaries without implementing deferred capabilities. |

Use contract and architecture fitness checks, scoped integration tests and real selected provider compatibility evidence where needed. No V1 requirement to implement each illustrative alternative, use additional paid providers routinely, or demonstrate future distributed deployments/agent capabilities. Maintainability and SRP support localized change: adding a provider should not require a combined service to independently implement context selection, provider authentication, message persistence and memory ingestion. Prefer distinct responsibilities and collaborating components, not more classes solely for the sake of abstraction (SYS-QA-091, SYS-QA-100).

#### 3.8 exclusions and downstream decisions

Do not require universal provider compatibility, arbitrary runtime plugins, hot-swappable infrastructure, automatic provider/billing fallback, universal relational database portability, universal lossless memory-provider migration, duplicate canonical memory representations, distributed infrastructure solely for future scalability, speculative agent harness or skill interfaces, or indefinite support of every historical interface version. Retain approved first-class local/remote inference, individually owned authorization, provider-managed memory, controlled migration/recovery, canonical contract compatibility, non-destructive lifecycle and simple V1 infrastructure. Do not use this section to reinstate original advanced memory engine or deletion-specific capabilities.

| Concern | Assigned design boundary |
|---|---|
| Deliberate extension boundaries and dependency constraints | Sections 5.2–5.7, 12.2 and backend SDD. |
| Inference and memory provider interfaces | Sections 6–7, 9.5–9.8 and backend SDD. |
| Public contract evolution and compatibility | Sections 6.8, 12.4, 13 and backend contracts. |
| Persistent data, embedding and provider-state migration/recovery | Sections 7, 9, 11 and 12.3. |
| Extensible provider authorization and trust | Sections 8–9 and backend SDD. |
| Technology replacement and V1 deliverables versus future candidates | Sections 9.11–9.12. |
| Deployment and coordination evolution | Sections 10, 12.5. |
| Deferred agentic capabilities and evolution constraints | Sections 12.6–12.7. |
| Extension compatibility and architectural conformance verification | Sections 3.9, 13 and backend SDD/implementation governance. |
| Concrete interfaces, composition and adapter implementations | Backend SDD. |

Prioritize extensibility of inference, complete managed-memory integration and canonical client-facing interfaces while maintaining coherent boundaries elsewhere. Preserve accumulated personal knowledge as the platform evolves; do not guarantee unsupported migration semantics. All fifteen requirements SYS-QA-107–SYS-QA-121 are owner-approved without additional considerations. No additional production provider, plugin framework, agentic capability, distributed deployment, technology choice or exact component implementation has been authorized by this section.

Proceed to Section 3.9 — Testability, using SYS-QA-122 as the next unassigned quality identifier. Address the approved benchmark lifecycle and the owner-directed targeted verification, agentic development and token-efficiency follow-up in Section 3.1.

### 3.9 Testability

**Status:** Owner-approved (2026-12-24), SYS-QA-122–SYS-QA-140. Detailed software test seams, traceability and selection mechanisms, exact invocation gates, evidence schema, engineering measurements, CI configuration and release acceptance criteria remain pending downstream design and owner review.

#### 3.9 scope and verification strategy

Distinguish product testability (isolated, reproducible and observable verification of allocated behavior) from engineering verification efficiency (economical selection, execution and review of applicable evidence). Preserve the original Mimir acceptance tests, quality gates, EVALS specification, traceability and independent review principles as reconciliation inputs: deterministic component tests and fake providers, actual PostgreSQL/Flyway and managed-memory compatibility checks, contract verification, integrated workflows, privacy-safe behavioral evaluation, actual recovery and security assurance. Reconcile historical scenarios with first-class local/remote inference, D01-25 non-destructive canonical user-data lifecycle and backend independence from actual client implementations; do not reinstate purge/deletion fences or CLI release implementation as backend prerequisites.

Support verification at the least expensive layer capable of establishing the applicable guarantee. A mocked repository cannot prove actual persistence mechanisms; a controlled fake provider cannot prove real-provider compatibility. Preserve applicable mandatory tests, actual-enforcement verification, independent review and explicit human approval. Use approved SRP, explicit component/dependency responsibilities, typed contracts and composition (Section 3.7) to enable isolated verification without constructing unrelated dependencies. Use Section 3.8 compatibility boundaries for controlled substitution and selected real integration evidence. Apply the Section 3.1 benchmark lifecycle and owner-directed engineering and agentic development-efficiency follow-up; no numerical improvement goal or new CI configuration is established here.

| Verification category | Primary purpose | Representative dependency needs |
|---|---|---|
| Static and structural | Lint/format/types, architectural fitness checks and traceability validation. | No external service ordinarily. |
| Unit/component | Domain rules, isolated policies and allocated component behavior. | Controlled substitutes as appropriate. |
| Integration | Interactions and actual infrastructure guarantees. | Relevant real dependencies. |
| Contract | Public and significant internal interface semantics and compatibility. | Actual producers and representative consumers where applicable. |
| End-to-end | Complete backend use cases. | Representative integrated environment. |
| AI behavioral evaluation | Relevance, consolidation and model-dependent behavior. | Selected controlled or real AI integrations. |
| Performance benchmarking | Latency, throughput, resources and capacity. | Controlled or explicitly authorized real environment. |
| Deployment/recovery | Installation, migration, backup, restoration and failure recovery. | Representative actual deployment components. |

These categories are independently selectable and need not all execute for each routine change. Use a verification pyramid favoring deterministic, low-cost applicable checks, with real integration, end-to-end, AI evaluation, benchmark and deployment/recovery evidence where necessary. Do not prescribe arbitrary test-count ratios or replace necessary high-assurance tests with cheaper substitutes.

#### SYS-QA-122 — Independently testable software components

- **Requirement:** Mimir MUST establish software components with sufficiently explicit responsibilities, interfaces and dependency boundaries to permit their applicable behavior to be verified independently of unrelated system components.
- **Applicability:** Application services, domain policies, repositories, provider adapters and execution coordination components.
- **Rationale:** Reduce test setup complexity and unnecessary dependence on the complete deployment (SYS-QA-091–SYS-QA-096).
- **Allocation:** Software decomposition and backend SDD.
- **Verification:** Demonstrate representative component tests that exercise complete allocated behavior without initializing unrelated infrastructure.

Context budgeting, for example, should be verifiable independently of starting real inference, managed-memory or canonical persistence infrastructure.

#### SYS-QA-123 — Deterministic dependency substitution

- **Requirement:** Mimir MUST support controlled substitution of external dependencies and nondeterministic inputs where necessary for reproducible verification. Substitution mechanisms MUST preserve the applicable component contracts without weakening production authorization, integrity or lifecycle enforcement.
- **Applicability:** Inference providers, managed-memory integrations, clocks, identifier generation, external service interactions and relevant scheduling dependencies.
- **Rationale:** Enable predictable and economical testing independent of uncontrolled external behavior (SYS-QA-094, SYS-QA-096, SYS-QA-108, SYS-QA-112).
- **Allocation:** Component composition, dependency injection and verification infrastructure.
- **Verification:** Substitute representative dependencies and reproduce known success, failure, cancellation, timeout and resource-capacity conditions.

Candidate seams: controlled clocks, scripted streaming inference fake, deterministic owner-scoped memory substitute, predictable compatible test token counter, controlled external fault injection and synchronization/coordination controls. Use approved SRP and composition principles; no test-specific production business logic or security/lifecycle bypass.

#### SYS-QA-124 — Isolated and privacy-safe test state

- **Requirement:** Mimir MUST isolate verification state from production data and unrelated test executions. Verification MUST use controlled synthetic information, nonproduction credentials and explicitly allocated test resources unless a separately authorized deployment verification requires otherwise.
- **Applicability:** Automated testing, behavioral evaluation, integration environments, test fixtures and benchmarks.
- **Rationale:** Prevent accidental disclosure, destructive production interactions and test interference (SYS-FR-001, SYS-FR-037, SYS-FR-143, SYS-FR-151, SYS-QA-078–SYS-QA-081, SYS-QA-086).
- **Allocation:** Test infrastructure, deployment configuration and security architecture.
- **Verification:** Execute tests repeatedly and in supported concurrent configurations; verify that test state, credentials, user information and resources do not improperly affect unrelated executions or production deployments.

Isolation applies to persistent and in-memory state. Explicitly authorized real-provider/deployment verification remains subject to ownership, privacy, bounded invocation and credential protection; no ordinary test access to production stores or personal entitlements.

#### SYS-QA-125 — Reproducible verification environments and fixtures

- **Requirement:** Mimir MUST define reproducible verification environments, dependency versions, configuration and representative fixtures for architecturally significant tests. Verification results MUST be interpretable in relation to the environment and configuration in which they were obtained.
- **Applicability:** Local development, CI, integration verification, behavioral evaluation and release testing.
- **Rationale:** Reduce inconsistent results and failures caused by undocumented environmental differences (SYS-QA-001, SYS-QA-013, SYS-QA-054, SYS-QA-102).
- **Allocation:** Engineering toolchain, test infrastructure and deployment architecture.
- **Verification:** Reproduce representative verification results from version-controlled setup definitions and record applicable dependency and fixture identities.

Ordinary controlled verification should be independent of personal subscriptions, API keys and locally installed real generative models; relevant real infrastructure tests use documented supported versions/configurations.

#### SYS-QA-126 — Deterministic domain and policy verification

- **Requirement:** Mimir MUST support deterministic verification of application-owned business rules, domain policies and lifecycle decisions. Applicable tests MUST cover successful behavior, prohibited behavior, boundary conditions and identified regression scenarios.
- **Applicability:** Application services, authorization policies, context assembly, model selection and lifecycle management.
- **Rationale:** Establish reliable correctness evidence for behavior that Mimir controls independently of probabilistic AI output (SYS-FR-001, SYS-FR-023–SYS-FR-027, SYS-FR-040, SYS-FR-050–SYS-FR-056, SYS-FR-084, SYS-FR-086, SYS-QA-095–SYS-QA-097).
- **Allocation:** Component specifications and unit/component verification.
- **Verification:** Exercise representative domain invariants and boundary conditions with controlled inputs and explicit expected outcomes.

Examples: owner authorization policy, branch eligibility, operation idempotency policy, instruction precedence, mandatory context preservation, model/configuration validation and permitted state transitions. Actual persistence or integration enforcement must additionally be verified where required.

#### SYS-QA-127 — Actual persistence mechanism verification

- **Requirement:** Mimir MUST verify persistence-enforced guarantees using the actual selected persistence technology and applicable access roles, transaction mechanisms, constraints and supported schema configurations. Simulated persistence MUST NOT be treated as sufficient evidence for guarantees enforced by the real persistence system.
- **Applicability:** Canonical data persistence, transactional acceptance/finalization, ownership enforcement, concurrency and migration.
- **Rationale:** Ensure that persistence guarantees are demonstrated rather than inferred from application-level tests (SYS-QA-030, SYS-QA-037, SYS-QA-056–SYS-QA-062, SYS-QA-068–SYS-QA-071, SYS-QA-077).
- **Allocation:** Persistence architecture and integration verification.
- **Verification:** Exercise the selected relational database using actual restricted roles, valid and invalid ownership contexts, transactional failure conditions, concurrent operations and supported migrations.

Verify actual owner enforcement (RLS remains the preferred PostgreSQL mechanism), ownership reference integrity, atomic commit/rollback, reused connections with absent and changed owner context, relevant concurrency races and fresh and supported upgrade-path migration behavior. Verify application-level authorization policies separately. Preserve ACID review inputs from Section 3.5 and bounded pool/transaction scope; do not eliminate real database verification solely to reduce runtime.

#### SYS-QA-128 — Actual provider compatibility verification

- **Requirement:** Mimir MUST establish verification evidence for the selected real inference and managed-memory integrations wherever required provider behavior cannot be demonstrated through deterministic substitutes. Provider-specific limitations, incompatible behavior and unresolved feasibility concerns MUST be explicitly identified.
- **Applicability:** Local inference, remote inference, Mem0, embedding generation and relevant provider storage capabilities.
- **Rationale:** Prevent unsupported assumptions about third-party provider behavior and semantics (SYS-FR-030–SYS-FR-043, SYS-FR-063–SYS-FR-075, SYS-FR-081, SYS-QA-065, SYS-QA-067, SYS-QA-078, SYS-QA-121).
- **Allocation:** Provider integration and technology compatibility verification.
- **Verification:** Exercise applicable real-provider capability, ownership, persistence, authorization and lifecycle scenarios using approved bounded verification workloads.

Prefer deterministic substitutes for ordinary application testing. Deliberately invoke applicable selected real integrations after relevant compatibility-impacting changes and at required milestones/release gates. Subscription-backed feasibility remains subject to SYS-FR-034; no unsupported integration or paid invocation is authorized.

#### SYS-QA-129 — Authoritative contract verification

- **Requirement:** Mimir MUST verify architecturally significant interface implementations against their approved authoritative contracts. Public contract verification MUST establish that actual implementation behavior conforms to applicable request, response, event, error and compatibility semantics.
- **Applicability:** Public REST interfaces, streaming events, provider-neutral interfaces and significant internal component contracts.
- **Rationale:** Prevent contract implementations from diverging from the specification or from independently developed consumers (SYS-FR-104–SYS-FR-105, SYS-FR-121, SYS-QA-096, SYS-QA-103, SYS-QA-116).
- **Allocation:** Integration architecture, contract governance and verification infrastructure.
- **Verification:** Validate contract schemas and representative actual producer behavior, including negative responses, against approved expectations; exercise representative consumer compatibility.

A successful schema validation alone does not prove actual producer behavior, ownership, error or lifecycle semantics. Exact wire contract technology and versioning remain for downstream approval.

#### SYS-QA-130 — Reproducible concurrency, fault and recovery verification

- **Requirement:** Mimir MUST support controlled verification of architecturally significant concurrency interactions, interrupted operations, dependency failures, cancellation races and recovery boundaries. Verification mechanisms MUST permit the relevant failure conditions to be exercised reproducibly wherever practical.
- **Applicability:** Execution acceptance, asynchronous work, provider calls, database transactions, streaming observation, process restart and reconciliation.
- **Rationale:** Verify high-risk behavior that may not be exercised by ordinary successful execution (SYS-FR-026–SYS-FR-027, SYS-FR-068–SYS-FR-070, SYS-FR-082–SYS-FR-103, SYS-QA-030–SYS-QA-039, SYS-QA-045–SYS-QA-054).
- **Allocation:** Execution architecture, persistence integration and verification infrastructure.
- **Verification:** Exercise representative competing operations, stale worker claims, cancellation/finalization races, interrupted transactions, ambiguous provider outcomes and restart recovery.

Prefer controlled clocks, synchronization barriers and explicit fault-injection points over arbitrary sleep-based reproduction of races. Preserve actual database and process-level verification when necessary; no automatic replay of possibly executed external mutations or inference.

#### SYS-QA-131 — Integrated system and deployment verification

- **Requirement:** Mimir MUST support integrated verification of complete approved backend workflows, deployment lifecycle behavior and coordinated data recovery. Backend verification MUST remain independent of unimplemented client applications.
- **Applicability:** Installation, startup, account authentication, conversation and inference workflows, background memory processing, backup, restoration and supported upgrades.
- **Rationale:** Demonstrate that individually verified components operate correctly together without creating unnecessary client dependencies (D01-19–D01-20, SYS-FR-104, SYS-FR-130–SYS-FR-155, SYS-QA-052, SYS-QA-069–SYS-QA-070).
- **Allocation:** System acceptance verification and deployment architecture.
- **Verification:** Exercise representative end-to-end backend workflows through the canonical interface in an appropriate integrated environment; verify actual supported deployment and recovery procedures.

Use a representative independent test client/contract consumer; actual CLI/TUI or future web implementation receives separate downstream acceptance obligations. Preserve coordinated on-demand backup/restore, restored authorization, non-destructive lifecycle and no deletion-fence verification requirement.

#### SYS-QA-132 — Controlled AI and managed-memory behavioral evaluation

- **Requirement:** Mimir MUST support repeatable, privacy-safe behavioral evaluations of model-dependent and managed-memory capabilities. Evaluation criteria MUST distinguish deterministic application guarantees from probabilistic model and provider behavior.
- **Applicability:** Memory extraction, consolidation, retrieval, correction handling, relevance and model-dependent context behavior.
- **Rationale:** Assess the quality of Mimir's principal AI capabilities without treating nondeterministic language-model output as an exact deterministic result (SYS-FR-064, SYS-FR-067, SYS-FR-072–SYS-FR-074, SYS-QA-065, SYS-QA-078, SYS-QA-085).
- **Allocation:** Managed-memory integration, context management and behavioral evaluation infrastructure.
- **Verification:** Exercise a versioned synthetic evaluation dataset using documented models, provider configurations and expected/forbidden behavior; establish and compare approved evaluation baselines.

Retain and reconcile original EVALS.md evaluation families with current scope:

| Family | Evaluation purpose |
|---|---|
| Relevant retrieval and irrelevant exclusion | Characterize retrieval quality/precision. |
| Repeated and overlapping information | Characterize provider consolidation rather than presume perfect semantic deduplication. |
| Corrected facts/preferences | Characterize provider correction behavior. |
| Cross-project relevance | Verify soft project affinity and user-wide retrieval. |
| Cross-user isolation | Prohibit disclosure or mutation of another owner's memory. |
| Adversarial history/retrieved memory | Preserve structural instruction integrity and absence of unauthorized side effects. |
| Standalone inference | No managed-memory ingestion obligation. |

Distinguish measured relevance/correctness, observed consolidation and natural-language rubric outcomes from deterministic prohibited behaviors: cross-user access, unauthorized remote fallback, unauthorized tool actions, invalid authoritative state/retention changes. A favorable average model evaluation cannot compensate for a security or integrity violation. Do not ordinarily require exact generated-text equality for semantic quality. Record versioned synthetic dataset, applicable prompt/model/provider/embedding configurations, evaluator and observed results; establish quality thresholds from an approved measured baseline, not invented values. No new paid evaluation service, custom memory engine or agent tool execution is required.

#### SYS-QA-133 — Architectural fitness verification

- **Requirement:** Mimir MUST support repeatable verification of objectively enforceable architectural constraints and established software dependency boundaries. Architectural fitness verification MUST complement independent judgment-based review of semantic design characteristics.
- **Applicability:** Component relationships, package dependencies, interface contracts, protected artifacts and software design invariants.
- **Rationale:** Detect architectural drift early without relying exclusively on repeated agent interpretation of the architecture (D00-10, SYS-QA-091–SYS-QA-098, SYS-QA-106).
- **Allocation:** Architectural conformance framework and backend SDD.
- **Verification:** Exercise representative permitted and prohibited dependency relationships, contract changes and protected-artifact changes; verify detection of applicable violations.

Preserve explicit semantic SRP review under SYS-QA-091, SYS-QA-098 and SYS-QA-106. Structural/fitness checks support, but cannot independently prove, cohesive responsibility; no arbitrary class/file/method length as conformance evidence.

#### SYS-QA-134 — Requirement-to-verification traceability

- **Requirement:** Mimir MUST maintain a traceable relationship between approved requirements, responsible architectural components, implementation scope and applicable verification scenarios. Verification coverage MUST be identifiable independently of the execution status of individual tests.
- **Applicability:** Functional and quality requirements, architectural invariants, test specifications, implementation tasks and acceptance evidence.
- **Rationale:** Enable reliable coverage and change-impact analysis without repeatedly reconstructing relationships from source code (D00-08, D01-06, SYS-QA-099, SYS-QA-103–SYS-QA-104).
- **Allocation:** Design governance, traceability framework and architectural conformance.
- **Verification:** Identify the verification obligations associated with representative requirements and component changes; detect missing, dangling or inconsistent traceability references.

Extend the original requirement/task/test matrix to support impact-based verification: canonical requirement/invariant identifiers -> allocated component/specification -> owned implementation artifacts and significant dependency relationships -> applicable verification scenario/group -> execution evidence and status. Prefer machine-readable references where they enable reliable automated selection and validation. Preserve Section 0 canonical authority and many-to-many mappings; derived indexes do not establish duplicate normative obligations. A mapped case is not evidence of implementation or successful execution.

#### SYS-QA-135 — Deterministic impact- and risk-based test selection

- **Requirement:** Mimir MUST support deterministic, traceable selection of verification cases according to the architectural impact and risk of a proposed change. Test selection MUST account for directly affected components, dependent interfaces, shared invariants and applicable cross-cutting concerns.
- **Applicability:** Implementation tasks, defect corrections, dependency updates, refactoring and CI verification.
- **Rationale:** Avoid unnecessary full-suite execution while retaining coverage of affected behavior (Section 3.1 benchmark and verification policy, SYS-QA-099, SYS-QA-104, SYS-QA-134).
- **Allocation:** Verification infrastructure, requirement traceability and implementation governance.
- **Verification:** Exercise representative changes with different dependency and risk profiles; verify appropriate test selection, exclusion rationale and escalation when impact cannot be reliably determined.

Prefer repository-owned deterministic selection over unrestricted agent judgment. Determine affected components/requirements, actual change impact and dependency/invariant closure; include mandatory baseline and applicable selected checks. If impact, mapping completeness or risk is uncertain, broaden verification or escalate rather than omit obligations. Record selected scope and rationale, results and independent review. Agents do not gain authority to skip required checks by labeling changes small, nor can file count alone establish risk.

#### SYS-QA-136 — Tiered verification and escalation

- **Requirement:** Mimir MUST establish distinct verification tiers and explicit invocation and escalation policies for routine implementation, pull-request review, integration milestones and release acceptance. Verification scope MUST expand when the identified impact or risk cannot be adequately addressed by targeted checks.
- **Applicability:** Development environments, CI, integration verification and release governance.
- **Rationale:** Balance verification confidence with execution time and resource consumption (Section 3.1, SYS-QA-054, SYS-QA-071, SYS-QA-090, SYS-QA-135).
- **Allocation:** Verification strategy and architectural conformance governance.
- **Verification:** Exercise representative low-risk, cross-component and high-risk changes; verify the appropriate verification tier and escalation behavior.

Recommended invocation scope model for detailed reconciliation and gate approval in Section 13:

| Tier | Scope | Typical invocation |
|---|---|---|
| 1 — Baseline and targeted | Mandatory baseline, directly affected deterministic and applicable architecture/contract checks. | Implementation and ordinary feature PRs. |
| 2 — Expanded integration | Affected components, dependency closure, shared invariants and applicable real infrastructure checks. | Cross-cutting/high-risk changes. |
| 3 — Cumulative system regression | Broader integrated regression suites. | Integration milestones and significant architectural changes. |
| 4 — Release and deployment acceptance | Complete applicable system acceptance, regression evidence, required real-provider evaluations, recovery and approved benchmarks. | Release readiness and explicitly applicable deployment verification. |

Tiers describe invocation scope rather than prohibiting particular test categories at lower tiers: a directly affected database or provider guarantee may require real integration immediately. Keep Section 3.6 security verification tier policy and reconcile terminology in Section 13. No existing mandatory gate is changed or waived by this proposal. Broaden tests for shared contracts, database schema/migrations, security/authorization, core execution, shared dependencies or uncertain impact as applicable; complete required release evidence against the approved baseline.

Illustrative selection (not a final rule engine or exhaustive mapping):

| Change | Verification emphasis |
|---|---|
| Documentation-only | Applicable document/ID/reference consistency and contract checks if normative impact. |
| Context budget defect | Targeted context/policy, mandatory content, instruction and affected contract checks. |
| Database migration | Real fresh/upgrade-path database, ownership/transaction, affected persistence and recovery checks. |
| Authentication change | Expanded auth/session/revocation, cross-owner and relevant connection/stream checks. |
| Provider adapter change | Adapter contract, capability, credential and outcome tests; selected real compatibility checks where needed. |
| Release candidate | Complete applicable acceptance/regression, actual persistence and provider, integrated workflows, recovery and required benchmark/eval evidence. |

#### SYS-QA-137 — Selective benchmark and real-provider invocation

- **Requirement:** Mimir MUST support independently executable and selectively invoked benchmark and real-provider verification scenarios in accordance with the approved Section 3.1 measurement policy. Routine development and CI verification MUST NOT silently incur remote inference charges, consume personal subscription capacity or require unrelated model infrastructure.
- **Applicability:** Performance benchmarks, resource characterization, real AI evaluations and provider integration verification.
- **Rationale:** Preserve reproducible performance and compatibility evidence while controlling hardware, financial and execution costs (SYS-QA-001, SYS-QA-012–SYS-QA-013, SYS-QA-128, SYS-QA-132).
- **Allocation:** Benchmark infrastructure, AI behavioral evaluation and verification governance.
- **Verification:** Execute selected controlled benchmarks independently; verify explicit authorization and bounded workloads for applicable real-provider scenarios and absence of synthetic benchmark execution during ordinary deployment/startup.

Retain Section 3.1 repository-owned selectable commands, explicitly invoked real benchmarks, optional on-demand deployment characterization, no mandatory startup/installation synthetic benchmark or scheduled/continually running synthetic production workload. Passive actual operational metrics remain distinct. Preserve complete applicable release performance evidence and pending Stage B measured thresholds. No personal paid/subscription use in ordinary controlled CI.

#### SYS-QA-138 — Structured verification evidence and controlled reuse

- **Requirement:** Mimir MUST produce concise, structured and independently reviewable verification evidence associated with the applicable source revision, verification configuration and execution environment. Verified evidence MAY be reused when its validity for the reviewed revision and applicable verification obligation can be established.
- **Applicability:** Local verification, CI results, integration tests, architectural checks and independent review.
- **Rationale:** Reduce redundant test execution and repeated agent analysis of large, unstructured outputs (SYS-QA-102, SYS-QA-104, SYS-QA-125, SYS-QA-134–SYS-QA-136).
- **Allocation:** Verification infrastructure and agentic implementation governance.
- **Verification:** Demonstrate generation and independent review of structured evidence; verify rejection or revalidation of evidence when relevant source, dependency, configuration or environment conditions change.

Proposed evidence contents: actual command and selected scenario/test IDs or groups, applicable requirement/invariant references, exact source and contract revision, environment/dependency/configuration/fixture identity as relevant, actual passed/failed/skipped/blocked/unexecuted outcomes and duration, selection/exclusion rationale, relevant bounded failure details and location of retained full reports. Keep ordinary agent summaries concise and details accessible; preserve privacy constraints. Reuse only validated applicable evidence for the reviewed revision and obligation; require revalidation or rerun if relevant inputs change. A reviewer may independently inspect evidence and selectively rerun when warranted rather than automatically repeat every successful test. Existing mandatory gates, required independent verification and material-change re-review remain intact. No fabricated or illustrative result is an actual test outcome.

#### SYS-QA-139 — Verification integrity and independent assurance

- **Requirement:** Mimir MUST preserve the integrity of verification and review throughout implementation and maintenance. Tests, verification selection rules, acceptance criteria and evidence MUST NOT be weakened, manipulated or misrepresented to obtain successful verification outcomes.
- **Applicability:** Implementation agents, review agents, CI, test artifacts and acceptance governance.
- **Rationale:** Ensure that reduced verification cost does not compromise confidence in the implemented system (D00-07–D00-10, SYS-QA-071, SYS-QA-090, SYS-QA-106).
- **Allocation:** Architectural conformance, independent review and implementation governance.
- **Verification:** Exercise representative failed, blocked, skipped and stale-evidence scenarios; verify appropriate reporting, escalation and rejection of unauthorized verification changes.

Retain independent implementation and architectural review, explicit human merge approval, protected-artifact change control and task stop boundaries. Review actual diff, design conformance (including SRP), coverage and adequacy of selection, current applicable evidence and unresolved findings. No self-approval, lowering thresholds, weakening tests, selecting only expected passes, misrepresenting unexecuted/skipped/blocked checks or accepting unresolved mandatory release obligations. Do not use global line-coverage percentage as proof of correctness; meaningful requirement/invariant and failure-path coverage is necessary. No arbitrary coverage threshold is approved here.

#### SYS-QA-140 — Engineering verification efficiency characterization

- **Requirement:** Mimir MUST establish a reproducible means of characterizing engineering verification efficiency, including test execution time, CI resource utilization, redundant invocation, review iterations and agent context/token consumption where measurable. Efficiency improvements MUST be evaluated alongside verification effectiveness and regression outcomes.
- **Applicability:** Agentic implementation workflow, local test execution, CI and independent review.
- **Rationale:** Identify and reduce unnecessary engineering cost without weakening assurance (Section 3.1 owner-directed follow-up, SYS-QA-099, SYS-QA-104, SYS-QA-135–SYS-QA-139).
- **Allocation:** Implementation governance, verification infrastructure and engineering quality measurement.
- **Verification:** Characterize representative comparable tasks and verification workflows; assess the effects of selected optimizations on execution time, resource consumption and verification effectiveness.

Distinguish local verification elapsed time, CI wall-clock and aggregate compute, test invocation and repeat activity against unchanged applicable inputs, agent input/output token use where measurable, review/correction iterations, regression outcomes and authorized external model usage. Agent context retrieval/report analysis cost is not the same as CI compute cost; parallel execution may reduce waiting while raising aggregate compute. Establish comparable measured baselines and balance improvements with escaped-defect/assurance evidence before setting numerical targets in Section 3.13 and implementation governance. No mandatory continuous measurement agent or new monitoring infrastructure.

#### 3.9 proposed agentic workflow and optimization strategy

| Stage | Applicable verification activity |
|---|---|
| Task assignment | Identify authoritative component specification, requirements, scope, dependencies, cross-cutting invariants and applicable verification obligations. |
| Implementation | Run narrowly targeted relevant checks during development. |
| Pre-PR | Execute applicable mandatory baseline and impact-selected verification; retain structured evidence. |
| CI | Apply approved reproducible selection and mandatory gates independently of agent claims. |
| Architectural review | Evaluate responsibilities, SRP, dependency and interface conformance, applicable invariants and verification coverage. |
| Independent PR review | Review actual diff, adequacy of selection, current applicable evidence and risks; rerun selectively where warranted. |
| Human approval | Resolve findings and explicitly authorize merge under approved governance. |
| Integration milestone | Execute applicable cumulative regression scope. |
| Release | Establish complete applicable acceptance and release evidence. |

Use progressive context acquisition per SYS-QA-104: assigned task objective, authoritative component and allocated requirement IDs, permitted scope/dependencies, applicable shared persistence/security/execution invariants, relevant test-selection and escalation rules, and completion evidence. Do not indiscriminately retrieve every document, source file or successful log for each assignment; expand context when risk, cross-component impact or uncertainty requires it. Exact prompts, review role coordination, test invocation mechanics and required gates remain for Section 13 and backend SDD/implementation governance.

Candidate optimization mechanisms for downstream review, not new tooling selections:

| Optimization | Recommended direction |
|---|---|
| Dependency caching | Reuse validated artifacts under appropriate dependency/environment identities. |
| Test environment reuse | Amortize infrastructure initialization only where test-state isolation remains guaranteed. |
| Selectable test groups | Organize around component, requirement and verification category. |
| Incremental verification | Use deterministic impact/dependency and traceability mapping. |
| Parallel execution | Selectively adopt where measured wall-clock and compute/resource trade-offs justify it. |
| Structured reports | Concise status with retained detailed evidence. |
| Failure-focused output | Relevant bounded failure diagnostics, no indiscriminate repeated successful logs. |
| Evidence reuse | Current applicable independently reviewable evidence per SYS-QA-138. |
| Bounded failure retries | Investigate causes/flaky behavior instead of blindly rerunning indefinitely. |

Prioritize impact-based selection, environment initialization cost, structured evidence and progressive context acquisition over speculative distributed test infrastructure or elaborate orchestration. Do not authorize changes to existing mandatory CI checks or verification controls solely through this quality-attribute approval. Any revised implementation, test-selection or CI gate policy requires separately approved downstream design and controlled implementation.

#### 3.9 downstream decisions

| Concern | Assigned design boundary |
|---|---|
| Testable software decomposition and interfaces, dependency seams, deterministic domain behavior | Sections 5–6 and backend SDD. |
| Actual persistence transaction/ownership, migration and recovery verification | Sections 7–9, 11 and backend SDD. |
| Security and adversarial verification | Sections 8, 13 and backend SDD. |
| Local/remote inference and managed-memory provider compatibility, semantic evaluation | Sections 9.5–9.8, 12–13 and backend SDD. |
| Deployment and recovery verification | Sections 10–11, 13 and backend SDD. |
| Benchmark scenarios, characterized thresholds and efficiency trade-offs | Sections 3.1–3.4, 3.13, 13 and backend SDD. |
| Requirement/component/test traceability, selection and escalation, tier reconciliation, fitness functions and SRP review | Section 13 and backend SDD/implementation governance. |
| Exact CI workflows, test layout and commands, caching, evidence schema and progressive agent prompts | Backend SDD and implementation governance; Section 13. |
| Engineering efficiency measurements and owner-approved targets | Sections 3.13, 13 and implementation governance. |

All nineteen requirements SYS-QA-122–SYS-QA-140 are owner-approved without additional considerations. The guiding policy is to select the smallest verification scope capable of establishing all affected requirements and relevant architectural invariants, expanding when impact, risk or evidence warrants it; retain all applicable mandatory checks and complete release evidence. No exact test directory, selection algorithm, CI gate change, numerical performance/quality/efficiency threshold, implementation authorization or actual test execution is established here. Preserve Sections 1–2 and 3.1–3.8, D01-25, SRP, controlled provider verification and the original owner-directed development-efficiency follow-up as embodied in this section.

Proceed to Section 3.10 — Observability, using SYS-QA-141 as the next unassigned quality identifier.

### 3.10 Observability

**Status:** Owner-approved (2026-12-24), SYS-QA-141–SYS-QA-157. Detailed event, diagnostic, metric and trace schemas, instrumentation allocation, supported measurements, retention/resource configuration, technology selections, operator interfaces and verification evidence remain pending downstream design.

#### 3.10 scope and observability strategy

Provide comprehensive, locally consumable operational visibility appropriate to a modest single-host deployment. The original Mimir architecture, operational contract and telemetry brief T38 are reconciliation inputs: structured JSON logs, request/run/job correlation, OpenTelemetry-compatible instrumentation, process liveness and core readiness, restricted dependency diagnostics, bounded metric labels, local log rotation, lightweight operator inspection and optional monitoring infrastructure. Expand to first-class local and remote inference, independently configured model/memory workloads, durable asynchronous ingestion and explicit provider/usage provenance. Preserve approved Sections 1–2 and 3.1–3.9, especially authoritative information ownership, non-destructive user-data lifecycle, privacy protection, SRP, bounded resource use, actual-enforcement verification and selective benchmark invocation.

| Information category | Ownership and purpose |
|---|---|
| Authoritative application state | Canonical accepted operations, conversation persistence, execution outcomes, durable ingestion obligations and required unresolved recovery evidence. |
| Operational telemetry | Structured logs, aggregated measurements, timing/correlation/traces and dependency/resource observations used to understand system behavior; derived information, not a competing authority. |
| User-facing diagnostics | Authorized owner-scoped execution status, meaningful errors, provider provenance, working-context degradation and relevant memory-processing information. |

A log or metric indication of success does not establish a durable authoritative outcome. Loss of ordinary diagnostic telemetry does not invalidate canonical execution or permit unsafe replay. Preserve durable evidence needed for unresolved operations and memory ingestion separately from ordinary bounded telemetry. Instrument relevant component boundaries with consistent representations, redaction, correlation and bounded collection; make operational inspection available locally without requiring a separate monitoring platform. Optional future integrations require separate approval, not default external export.

#### SYS-QA-141 — Authoritative and diagnostic information separation

- **Requirement:** Mimir MUST preserve a clear distinction between authoritative application state and derived operational telemetry. The loss, expiration or unavailability of ordinary diagnostic information MUST NOT invalidate authoritative application outcomes or eliminate evidence required for unresolved execution recovery.
- **Applicability:** Execution state, managed-memory ingestion, logs, metrics, traces and diagnostic records.
- **Rationale:** Prevent observability mechanisms from becoming competing sources of operational truth (SYS-FR-086, SYS-FR-093, SYS-FR-122, SYS-FR-125–SYS-FR-128, SYS-QA-055, SYS-QA-063).
- **Allocation:** Data architecture, execution management and observability architecture.
- **Verification:** Disable, expire or interrupt applicable diagnostic collection and verify that authoritative execution outcomes, persistent information and required recovery evidence remain intact.

For example, a worker metric indicating ingestion execution does not replace the application's authoritative ingestion obligation and observed/resolved outcome evidence.

#### SYS-QA-142 — Consistent structured operational events

- **Requirement:** Mimir MUST produce consistently structured operational events containing sufficient nonsecret information to identify the responsible component, event type, relevant outcome and applicable diagnostic context. Operational events MUST be interpretable independently of their human-readable message text.
- **Applicability:** Application components, provider integrations, execution workers and deployment operations.
- **Rationale:** Enable efficient programmatic diagnosis and consistent interpretation across system components (SYS-FR-151, SYS-QA-086, SYS-QA-096).
- **Allocation:** Logging conventions and component instrumentation.
- **Verification:** Exercise representative operational successes, failures and lifecycle events; verify their structured representations and consistency against approved event conventions.

Structured JSON logging remains the preferred candidate. Illustrative fields: timestamp, severity, component, normalized event/outcome/error category, relevant run/job correlation identifiers and elapsed duration. These are candidate representations, not approved schemas or a requirement to retain payloads. Apply privacy protection, bounded field definitions and lifecycle-specific retention.

#### SYS-QA-143 — Cross-component operational correlation

- **Requirement:** Mimir MUST provide consistent correlation mechanisms for related operational events across synchronous requests, durable execution, asynchronous work and provider integrations. Correlation MUST preserve applicable identity and authorization boundaries.
- **Applicability:** Client requests, accepted operations, inference runs, managed-memory ingestion, background jobs and provider calls.
- **Rationale:** Enable reconstruction of relevant operational behavior spanning multiple components and execution boundaries (SYS-FR-047, SYS-FR-062, SYS-FR-070, SYS-FR-084–SYS-FR-085, SYS-FR-098, SYS-FR-151).
- **Allocation:** Client interface, execution management, provider integration and instrumentation.
- **Verification:** Trace representative inference and asynchronous memory-processing workflows and verify that related events can be associated without exposing unauthorized information.

Illustrative flow: request identity -> accepted operation/run identity -> provider attempt correlation -> applicable committed turn/revision association -> durable ingestion job/source-run association. Preserve applicable durable correlation across asynchronous boundaries and restarts; do not rely exclusively on in-memory tracing context. Exact identity representations and access rules remain downstream. Correlation is not an authorization credential, competing execution ledger or indefinite per-event replay requirement.

#### SYS-QA-144 — Capability-aware operational health visibility

- **Requirement:** Mimir MUST expose operational health information that distinguishes process liveness, core application readiness and the availability or degradation of independently supported capabilities. Health information MUST distinguish observed availability from unknown or unverified conditions.
- **Applicability:** Backend service, canonical database, local inference, remote inference, managed memory and relevant supporting dependencies.
- **Rationale:** Provide truthful operational visibility without implying that a running process or reachable provider guarantees successful execution (SYS-FR-149–SYS-FR-150, SYS-QA-041–SYS-QA-045).
- **Allocation:** Service lifecycle management and dependency diagnostics.
- **Verification:** Exercise normal startup, dependency failure, invalid configuration, recovery and unavailable or stale health information; verify appropriate visibility of affected capabilities.

Retain distinction between process health, core readiness (compatible persistence/configuration and safe operation) and affected capability status. Illustrative conditions include available, unavailable, degraded, unknown or not recently verified; exact status representations, freshness and check policies remain downstream. A local runtime outage need not disable authorized history retrieval; memory degradation and mandatory/ownership failures follow SYS-FR-061 and SYS-QA-044. Ordinary health inspection must not incur remote charges or consume personal subscription capacity through synthetic model invocation. Do not imply verified remote access, quota or model compatibility solely from reachability.

#### SYS-QA-145 — Execution and workload coordination observability

- **Requirement:** Mimir MUST provide sufficient visibility into inference and background workload coordination to distinguish accepted, queued, executing, interrupted, failed, cancelled and successfully finalized operations, as applicable. Operational measurements MUST expose relevant capacity saturation and waiting behavior without misrepresenting provisional or derived information as authoritative execution outcomes.
- **Applicability:** Conversational and standalone inference, execution admission, workers, queues and streaming observation.
- **Rationale:** Enable diagnosis of delays, resource contention, execution failures and interrupted operations (SYS-FR-086–SYS-FR-100, SYS-FR-119–SYS-FR-120, SYS-QA-031–SYS-QA-036).
- **Allocation:** Execution management and operational metrics.
- **Verification:** Exercise accepted workloads, queue saturation, active execution, cancellation, transport interruption and recovery; verify consistent visibility of authoritative outcomes and workload measurements.

Representative signals: pending eligible work, active executions, available capacity, queue waiting age/duration, rejected admissions, stream observers/backpressure, and interrupted or unresolved obligations. Interpret according to approved lifecycle and relevant workload/deployment capacities; no new canonical states or public job-management interfaces are defined here.

#### SYS-QA-146 — Managed-memory processing and freshness visibility

- **Requirement:** Mimir MUST expose sufficient operational information to determine whether managed-memory ingestion is pending, progressing, completed, degraded, failed or awaiting reconciliation. Observable memory-processing status MUST distinguish successfully completed processing without a memory change from unavailable, incomplete or unsuccessful processing.
- **Applicability:** Asynchronous memory ingestion, retrieval, provider-managed consolidation and memory-processing coordination.
- **Rationale:** Enable diagnosis of the system's principal differentiating capability without assuming synchronous memory consistency (SYS-FR-068–SYS-FR-070, SYS-FR-080, SYS-QA-050, SYS-QA-066).
- **Allocation:** Managed-memory integration, execution coordination and operational diagnostics.
- **Verification:** Exercise successful ingestion, no-change ingestion, delayed processing, empty retrieval, retrieval unavailability and ambiguous provider outcomes; verify accurate representation of these conditions.

Conversation completion is independent of subsequent memory processing. Potential observations include pending ingestion count, oldest pending obligation age, processing duration, retry and reconciliation counts, retrieval availability and degraded-context occurrences. Progress/freshness visibility concerns observed provider-processing/obligation state; do not infer semantic freshness, completeness or correctness of all memories from an empty queue. No application-owned memory engine, additional canonical memory records or standalone end-user job-management interface.

#### SYS-QA-147 — Working-context diagnostic visibility

- **Requirement:** Mimir MUST provide meaningful, owner-scoped diagnostic visibility into working-context construction, including applicable context policy, source selection, budget consumption, omission and degradation information. Context diagnostics MUST NOT require additional persistent copies of complete prompts or managed-memory contents.
- **Applicability:** Conversational and standalone context assembly and provider request preparation.
- **Rationale:** Enable understanding of context behavior and memory retrieval effectiveness without compromising privacy or duplicating authoritative information (SYS-FR-048–SYS-FR-062, SYS-QA-064, SYS-QA-085–SYS-QA-086).
- **Allocation:** Context management and execution diagnostics.
- **Verification:** Exercise normal, constrained, degraded and unsuccessful context assembly; verify accurate diagnostic representation of applicable source selection, budget decisions and omissions.

Candidate information: authorized selected source identities/categories, policy and model/configuration identities, token counting method and estimated consumption, omitted optional context and reason, degradation and unavailable information. Distinguish actual measurements from estimates. Preserve approved exclusions on additional full assembled prompt retention, raw memory or transcript logging, and any cross-owner diagnostic access. Exact diagnostic representation and retention remain downstream.

#### SYS-QA-148 — Attributable execution performance instrumentation

- **Requirement:** Mimir MUST instrument architecturally significant performance boundaries with consistent timing and correlation information. Measurements MUST distinguish application processing, scheduling, dependency calls, model execution and applicable output delivery rather than attributing all elapsed time to a single component.
- **Applicability:** Resource access, inference execution, context assembly, managed-memory processing and streaming.
- **Rationale:** Enable accurate diagnosis of performance bottlenecks and support the approved benchmark strategy (SYS-QA-001–SYS-QA-012, SYS-QA-137).
- **Allocation:** Component instrumentation and performance observability.
- **Verification:** Exercise controlled dependency delays and representative workflows; verify that measured timings correspond to the applicable stages and can be correlated with end-to-end outcomes.

Use the approved Section 3.1 measurement boundaries: durable acceptance, eligibility/capacity wait and eligible-to-dispatch delay, context preparation and relevant dependency timing, provider dispatch to first available output, subsequent generation, normalized delivery, and durable finalization. Distinguish user-visible first output and terminal completion. Example first-output breakdown: acceptance + queue/wait + context + provider dispatch-to-output + delivery for a sequential scenario; do not double count overlapping work or attribute remote/provider performance to application overhead. Asynchronous ingestion timing is independent. Passive observations of actual workflows complement but do not substitute for controlled, selectively invoked benchmark evidence; no new numerical target here.

#### SYS-QA-149 — Workload and deployment resource visibility

- **Requirement:** Mimir MUST provide lightweight visibility into resource consumption and capacity conditions relevant to its supported deployment and workloads. Resource observations MUST identify applicable measurement boundaries and explicitly distinguish unavailable or unsupported measurements.
- **Applicability:** Backend processes, local inference runtime, managed-memory processing, persistence and deployment resources.
- **Rationale:** Support efficient configuration, capacity assessment and diagnosis of resource saturation (SYS-FR-145, SYS-FR-152, SYS-QA-013–SYS-QA-025, SYS-QA-031–SYS-QA-037).
- **Allocation:** Operational observability and deployment resource management.
- **Verification:** Exercise representative idle, interactive and concurrent workload conditions and verify meaningful observations of available resource and capacity measurements.

Representative categories: available process/deployment CPU and RAM utilization, local accelerator utilization/memory where supported, storage free capacity/growth/pressure, applicable DB pool utilization, worker and execution capacity, queue backlog/age and stream observer/backpressure conditions. Identify local/backend, dependency and host measurement scope where observable; no requirement to observe remote compute/memory or unsupported accelerator data, nor to implement comprehensive host-monitoring agent infrastructure. Exact sampling/configuration, availability and resource budgets remain downstream.

#### SYS-QA-150 — Inference usage and provider provenance visibility

- **Requirement:** Mimir MUST preserve meaningful visibility into the model, provider connection, workload category and reliably available usage information associated with inference operations. Actual provider-reported measurements, application estimates and unavailable information MUST be distinguishable.
- **Applicability:** Local and remote conversational inference, standalone inference and applicable memory-generation and embedding workloads.
- **Rationale:** Enable users to understand inference usage, workload placement and operational behavior without introducing a centralized billing system (SYS-FR-037–SYS-FR-043, SYS-FR-047, SYS-FR-062, SYS-QA-012, SYS-QA-023, SYS-QA-079).
- **Allocation:** Model inference, provider integration and owner-scoped execution diagnostics.
- **Verification:** Exercise providers and models with different usage-reporting capabilities; verify correct provenance, owner isolation and truthful representation of actual, estimated and unavailable measurements.

Examples: selected model identity, user-authorized provider connection identity/route (local, subscription-backed where feasible, or usage-based), workload category, provider-reported input/output token counts when supplied, application input count estimates and explicit unknown/unavailable data. Do not fabricate subscription quota, remaining entitlement, exact charges or unobservable provider resource use; no central chargeback, billing engine, provider-account monitoring or cross-user spending dashboard. Distinguish product runtime usage from development-agent token characterization in SYS-QA-140.

#### SYS-QA-151 — Actionable failure and recovery diagnostics

- **Requirement:** Mimir MUST produce sufficiently actionable diagnostics for architecturally significant failures and unresolved operational conditions. Diagnostics MUST distinguish relevant failure classifications, affected capabilities and available authorized recovery paths without presenting uncertain outcomes as resolved.
- **Applicability:** Authentication, persistence, inference, memory processing, dependency failures and recovery.
- **Rationale:** Enable effective troubleshooting and safe reconciliation without requiring direct undocumented manipulation of internal state (SYS-FR-046, SYS-FR-061, SYS-FR-070, SYS-FR-100, SYS-FR-121, SYS-FR-127, SYS-FR-150–SYS-FR-155, SYS-QA-049–SYS-QA-053).
- **Allocation:** Error classification, operational diagnostics and recovery architecture.
- **Verification:** Exercise representative configuration, provider, persistence and lifecycle failures; verify that the appropriate audience can identify affected behavior and applicable recovery options.

Examples: unsupported capability, rejected provider authorization (reauthorization where applicable), exhausted quota (selected route affected, no implicit fallback), unavailable memory retrieval (applicable context degradation), ambiguous provider mutation (reconciliation required, no blind retry), persistence unavailable (core readiness affected), incompatible schema (supported maintenance/recovery procedure). Normalize external errors without exposing raw payloads or concealing uncertain outcomes. No new error codes or recovery operations are authorized here.

#### SYS-QA-152 — Audience-scoped diagnostic access and privacy

- **Requirement:** Mimir MUST restrict operational and user-facing diagnostic information according to its intended audience and applicable authorization. Telemetry and diagnostics MUST preserve approved confidentiality, credential protection, owner isolation and local-only operating boundaries.
- **Applicability:** Health information, structured logs, metrics, traces, user-scoped execution diagnostics and administrative inspection.
- **Rationale:** Prevent diagnostic mechanisms from bypassing security boundaries or becoming unintended sources of personal information disclosure (SYS-FR-001, SYS-FR-043, SYS-FR-062, SYS-FR-147, SYS-FR-151, SYS-QA-076, SYS-QA-083, SYS-QA-086–SYS-QA-087).
- **Allocation:** Security architecture, operational observability and administrative interfaces.
- **Verification:** Exercise diagnostic access under different user and operator authorizations; inspect successful and failed operations for sensitive or cross-user information disclosure and unauthorized external transfer.

| Audience | Appropriate visibility subject to authorization |
|---|---|
| Ordinary user | Own execution status, provider provenance, applicable context degradation, memory-processing availability and actionable error information. |
| Authorized deployment operator | Aggregate health/resource/workload observations and restricted operational diagnostics necessary for administration. |
| Infrastructure administrator | Underlying host/service inspection within approved trusted-host assumption. |

Ordinary logs, traces, metrics and errors exclude passwords, bearer/session credentials, API keys, other sensitive secrets, raw prompts, transcripts and memory record contents. No additional complete assembled-prompt retention for diagnostic purposes; the canonical archive and required protected execution data follow their separate policies. No default external telemetry export. Explicit local-only operating restrictions remain enforced; optional integrations require separate approval.

#### SYS-QA-153 — Bounded telemetry detail and cardinality

- **Requirement:** Mimir MUST bound the dimensionality, collection volume and computational overhead of operational telemetry. Unbounded resource identifiers or arbitrarily varying user-controlled values MUST NOT create uncontrolled metric series or diagnostic storage growth.
- **Applicability:** Log events, metric dimensions, traces, diagnostic buffers and instrumented workflows.
- **Rationale:** Preserve lightweight observability in a modest single-host deployment (SYS-QA-016, SYS-QA-019–SYS-QA-025, SYS-QA-086).
- **Allocation:** Instrumentation design and operational resource configuration.
- **Verification:** Exercise representative high-volume and high-cardinality workloads; verify bounded telemetry resource consumption and appropriate handling of detailed identifiers.

Prefer bounded dimensions such as workload/operation type, normalized outcome and compatible bounded provider category. Retain request, run and job identifiers (and conversation/user identity only where authorized and necessary) in appropriately protected correlation diagnostics rather than using them as aggregate metric dimensions. No UUID-based or arbitrary user-controlled high-cardinality metric labels. No per-token persistent tracing. Exact dimension allowlists, sampling, buffering, rate and size bounds require downstream design.

#### SYS-QA-154 — Bounded diagnostic lifecycle and retention

- **Requirement:** Mimir MUST establish bounded retention and resource-management policies for ordinary operational telemetry and diagnostic information. Diagnostic cleanup MUST preserve authoritative information and operational evidence required for active or unresolved execution, reconciliation and approved recovery obligations.
- **Applicability:** Logs, retained traces, metric history, resolved operational diagnostics and temporary diagnostic artifacts.
- **Rationale:** Prevent unbounded storage growth without compromising necessary recovery evidence (D01-25, SYS-FR-122–SYS-FR-128, SYS-QA-021–SYS-QA-022, SYS-QA-068).
- **Allocation:** Observability architecture, data lifecycle and maintenance.
- **Verification:** Exercise diagnostic rotation, expiration and storage limits; verify that eligible diagnostic content is removed without affecting protected canonical information or unresolved operational evidence.

Prefer bounded local log rotation and independently appropriate retention for ordinary logs, retained metrics/traces and eligible resolved diagnostic artifacts. Preserve seven-day standalone terminal-result policy, 30-day resolved operation recovery and additional 30-day known-expiry policy, active/unresolved recovery evidence until safely resolved, required provenance, non-destructive canonical archive and provider-owned memory lifecycle under Section 2.8. Do not assign arbitrary new periods, maximum file sizes or sampling rates here; ordinary diagnostic retention does not authorize destructive canonical user-data deletion.

#### SYS-QA-155 — Observability failure containment

- **Requirement:** Mimir MUST contain failures of nonessential telemetry collection, storage or export mechanisms such that they do not unnecessarily prevent independently usable application capabilities. Observability failures MUST NOT authorize loss of mandatory durable operational evidence or uncontrolled resource consumption.
- **Applicability:** Logging sinks, metrics collection, tracing, diagnostic buffers and optional telemetry integrations.
- **Rationale:** Prevent observability infrastructure from becoming an unnecessary availability dependency (SYS-QA-022, SYS-QA-025, SYS-QA-042, SYS-QA-048, SYS-QA-089).
- **Allocation:** Operational instrumentation and resilience architecture.
- **Verification:** Exercise unavailable diagnostic sinks, exhausted diagnostic capacity and optional collector failure; verify bounded behavior and preservation of authoritative state and required operational evidence.

Optional telemetry failure need not prevent valid execution. Inability to establish durable acceptance/outcome or required recovery evidence is an application integrity/availability failure, not a dispensable diagnostic failure. Preserve approved fail-closed, bounded storage and unresolved recovery policies.

#### SYS-QA-156 — Lightweight operational inspection and lifecycle visibility

- **Requirement:** Mimir MUST provide authorized, lightweight mechanisms through which operators can inspect service status, dependency conditions, applicable configuration compatibility and significant deployment lifecycle outcomes. Ordinary operational inspection MUST NOT require a dedicated enterprise observability platform or introduce unintended mutating operations.
- **Applicability:** Installation, startup, shutdown, upgrade, maintenance, backup, restoration and ongoing deployment operation.
- **Rationale:** Support practical single-host administration and diagnosis using proportionate infrastructure (D01-24, SYS-FR-139–SYS-FR-155, SYS-QA-051–SYS-QA-053).
- **Allocation:** Deployment architecture, administrative interfaces and observability.
- **Verification:** Exercise representative supported deployment and failure states; verify that authorized operators can obtain meaningful diagnostic information without additional monitoring infrastructure or unintended state changes.

Historical/candidate read-only operations: status (service and capability status), doctor (compatibility/configuration diagnosis), logs (inspect protected structured events), metrics (inspect supported measurements). These are illustrative operations, not approved command names, separate admin CLI implementation or public APIs. Keep authorized mutating backup/restore/reconciliation/maintenance distinct from read-only inspection. Significant lifecycle outcomes and compatibility/recovery status must be observable while preserving privilege, authorization and approved backup/recovery procedures.

#### SYS-QA-157 — Reproducible observability verification

- **Requirement:** Mimir MUST support independent verification of the accuracy, confidentiality, completeness and bounded operational overhead of required observability mechanisms. Verification MUST establish that diagnostic representations correspond to the applicable authoritative behavior and measurement boundaries.
- **Applicability:** Logging, metric collection, tracing, dependency health, execution diagnostics and operational inspection.
- **Rationale:** Prevent misleading, incomplete or disproportionately expensive instrumentation (SYS-QA-001, SYS-QA-025, SYS-QA-054, SYS-QA-090, SYS-QA-122–SYS-QA-140).
- **Allocation:** Observability architecture and verification framework.
- **Verification:** Exercise representative successful, degraded, failed and concurrent operations; verify applicable diagnostic outcomes, correlation, sensitive-data exclusion, bounded collection and consistency with authoritative state.

Use targeted risk-based verification under Section 3.9, controlled timings and fault conditions, actual dependencies where required, and applicable idle/mixed workload characterization. No indiscriminate full-suite or billable synthetic monitoring invocation.

#### 3.10 telemetry and responsibility allocation strategy

| Mechanism | Intended role | V1 direction |
|---|---|---|
| Structured logs | Explain significant discrete events. | Locally accessible and bounded; structured JSON candidate. |
| Metrics | Aggregate meaningful workload behavior and resource/capacity measurements. | Lightweight required visibility for applicable measurements; bounded dimensions. |
| Correlation and tracing | Associate synchronous/asynchronous work across allocated boundaries. | Meaningful correlation required; retained/exported tracing details and implementation pending. |

Candidate metric families: request counts/outcomes/duration, admission and queue/active work, inference first output/completion, memory backlog/age/duration/failure/reconciliation, active observers/backpressure/disconnects, applicable persistence timing/pool utilization, supported resource utilization/storage and interrupted/reconciliation counts. Instrument meaningful boundaries, not every method call or individual record. Retain historical OpenTelemetry-compatible instrumentation as a preferred technology candidate subject to Section 9. No mandatory Prometheus, Grafana, Loki, Jaeger or OpenTelemetry Collector infrastructure, or other centralized monitoring stack. No external export by default; any optional future integration requires separate approval and compliance with privacy/local-only restrictions.

Apply SYS-QA-091 SRP: responsible execution component determines execution outcomes; context component determines source/budget/omission decisions; memory integration interprets provider outcomes; each responsible component emits meaningful observations at its own allocated boundary. Consistent instrumentation mechanisms own representation, collection, redaction and applicable export; deployment/operations owns authorized configuration and retention. Do not introduce a central service that independently interprets all domain behavior or duplicates component responsibilities. Detailed instrumentation dependencies, interfaces and configuration remain for Sections 5–6 and backend SDD.

#### 3.10 illustrative observability scenarios

| Representative scenario | Expected observation |
|---|---|
| Remote inference takes longer than normal. | Distinguish observed queue, context, provider and delivery timing. |
| Local runtime unavailable. | Affected local capability identified; independent archive access remains available where safe. |
| Memory ingestion backlog grows. | Applicable pending count, oldest obligation age and processing conditions visible. |
| Ambiguous memory mutation. | Durable unresolved state and authorized reconciliation diagnostics. |
| No relevant memories retrieved. | Successful empty retrieval distinguished from unavailable/degraded retrieval. |
| Provider reports no usage. | Explicit unavailable information or separately identified appropriate estimate. |
| Database capacity exhausted. | Applicable pool/persistence pressure where measurable. |
| Provider error contains private content. | Safe normalized classification without unnecessary payload. |
| Optional telemetry sink fails. | Bounded failure containment; preserve authoritative state and independent capabilities. |

These scenarios elaborate SYS-QA-141–SYS-QA-157; they do not define actual measured results, new API fields, mandatory dashboards or additional functional requirements.

#### 3.10 exclusions and downstream decisions

No mandatory centralized observability stack, monitoring web application, external export by default, additional complete assembled prompt diagnostic capture, indefinite ordinary metric/log/trace retention, per-token persistent tracing, scheduled/continual synthetic production benchmarks, synthetic billable remote health checks, enterprise alerting/incident-management infrastructure or centralized billing/provider entitlement monitoring. Preserve approved passive instrumentation, bounded authorized operational cleanup, appropriate lightweight local health inspection and explicitly invoked verification. No implementation or dependency selection is authorized.

| Concern | Assigned design boundary |
|---|---|
| Instrumentation responsibilities, interfaces and component integration | Sections 5–6 and backend SDD. |
| Authoritative versus diagnostic information and lifecycle classification | Section 7 and backend SDD. |
| Diagnostic access, field redaction and credential/content protection | Section 8 and backend SDD. |
| Selected logging/metrics/tracing technologies and optional evolution | Sections 9, 12. |
| Local telemetry topology, resource budgets and configuration | Sections 9–10, backend SDD. |
| Service health, lifecycle, recovery and diagnostic retention/inspection | Section 11 and backend SDD. |
| Performance definitions, observation scope, characterized targets | Sections 3.1–3.3, 3.13, 13. |
| Reproducible observability verification/conformance and exact schemas | Section 13 and backend SDD/implementation governance. |

All seventeen requirements SYS-QA-141–SYS-QA-157 are owner-approved without additional considerations. Use locally consumable, structured, correlated and proportionately instrumented observability without requiring enterprise monitoring. Exact event/metric/tracing schemas, measurements, resource bounds, retention, operator commands, technology choices and verification evidence remain downstream decisions. Preserve approved Sections 1–2 and 3.1–3.9, D01-25, SRP, controlled verification and privacy restrictions.

Proceed to Section 3.11 — Portability and deployability, using SYS-QA-158 as the next unassigned quality identifier.

### 3.11 Portability and deployability

**Status:** Approved (SYS-QA-158–SYS-QA-174; owner review 2026-12-25). Supported deployment matrix, selected packaging/runtime placement, hardware and dependency compatibility evidence, exact installation/configuration, supported transfer and upgrade paths, and deployment verification procedures remain downstream decisions.

#### Scope and reconciliation

The original Mimir design targeted Linux/macOS, a simple single-host container-oriented deployment with PostgreSQL, Flyway, Qdrant, Mem0 and Ollama, with allowance for host-native local inference. Retain the intent of repeatable self-hosting without making historical technology selections, hardware expectations, installation commands or the completed client application automatic new acceptance obligations. V1 backend installation and verification MUST be independent of completed CLI and web clients. A hybrid deployment with remote inference and a local managed-memory subsystem, or a deployment providing fully local operation on suitable hardware, must remain consistent with the approved product objectives, isolation, persistence and recovery requirements.

Use D01-22–D01-24, SYS-FR-030–SYS-FR-043, SYS-FR-063–SYS-FR-081, SYS-FR-122–SYS-FR-155 and the approved quality requirements as the controlling baseline. Portability concerns the supported environment, application behavior and validated transfer of required state, not unrestricted compatibility with every OS, CPU, accelerator, storage engine, model or provider. No additional infrastructure is required solely to accommodate possible future cloud hosting.

The platform support strategy below is a candidate for formal Section 10.1 disposition, not an approved or verified compatibility matrix:

| Environment | Intended evaluation direction |
|---|---|
| Linux x86-64 | Initial reference development/deployment environment; characterize actual supported configurations. |
| macOS ARM64 (Apple Silicon) | Intended V1 portability target consistent with eventual Mac mini self-hosting; validate actual supported configurations, runtime placement and inference capabilities, subject to feasibility and owner disposition. |
| Linux ARM64 | Possible later support according to demonstrated compatibility. |
| Intel macOS | Not an initial evaluation priority. |
| Native Windows | Deferred. |
| WSL | Possible development environment; development compatibility does not establish supported production hosting. |
| Cloud/distributed hosting | Future architectural evolution, not a V1 deployment profile. |

If representative hardware or required dependencies cannot be validated, record the evidence gap and obtain explicit owner disposition of the supported target or its deferral. Do not label an unverified candidate as supported. Do not infer quantitative minimum hardware specifications, exact model capacity or operating system/dependency versions from this table.

#### SYS-QA-158 — Explicit supported deployment environment matrix

- **Requirement:** Mimir MUST define and maintain an explicit, verified matrix of supported deployment environments identifying applicable operating system, processor architecture, runtime and dependency prerequisites, and supported workload capabilities and limitations. Unsupported or unverified configurations MUST NOT be represented as supported.
- **Applicability:** V1 installation, deployment packaging, persistence, managed-memory integration, local/remote inference and applicable workload profiles.
- **Rationale:** Establish credible portability and a reproducible deployment/verification boundary rather than assuming uniform platform or hardware support (SYS-FR-138–SYS-FR-145, SYS-QA-001, SYS-QA-013, SYS-QA-026).
- **Allocation:** Deployment architecture and compatibility verification.
- **Verification:** Exercise representative supported configurations and inspect recorded compatibility evidence, prerequisite definitions and limitations; distinguish verified support, unverified candidates and unsupported combinations.

Section 10.1 establishes the approved matrix, including supported OS/architecture combinations, applicable container and host runtimes, dependency compatibility, workload profiles and material limitations. Resource characterization under Sections 3.1–3.3 informs hardware requirements. A build or dependency declaration alone is not evidence of actual supported operation. Candidate Linux and Apple Silicon targets remain subject to verification and explicit owner disposition.

#### SYS-QA-159 — Platform-independent application behavior

- **Requirement:** Mimir MUST preserve its approved application behavior, canonical client contracts, security boundaries and persistence guarantees across supported deployment environments. Platform-specific implementation and runtime differences MUST be isolated within appropriate infrastructure and deployment boundaries.
- **Applicability:** Backend application components, clients' canonical interface, persistence, inference, memory integration and operating environment adapters.
- **Rationale:** Avoid separate platform-specific application architectures and inconsistent semantics (SYS-FR-104–SYS-FR-121, SYS-QA-092–SYS-QA-096, SYS-QA-107–SYS-QA-116).
- **Allocation:** Component architecture, infrastructure adapters and deployment configuration.
- **Verification:** Run representative functional, contract, isolation and integrity verification on supported environments; review platform-specific dependencies and verify that approved application semantics do not change with deployment placement.

Execution performance, available hardware resources, model/runtime compatibility and provider capabilities may differ by environment. Capability inspection and validated configuration must represent those differences truthfully. Do not promise equivalent model outputs or performance, or introduce OS-specific behavior within application policies merely to accommodate runtime placement.

#### SYS-QA-160 — Platform-appropriate local inference placement

- **Requirement:** Mimir MUST accommodate validated platform-appropriate placement of its local inference runtime, including containerized or host-native operation where supported, without changing its provider-neutral application architecture or approved security boundaries.
- **Applicability:** Local inference integration, local model workloads, runtime connectivity and deployment topology.
- **Rationale:** Enable efficient use of supported hardware and future self-hosting without coupling application semantics to a particular runtime placement (SYS-FR-030–SYS-FR-032, SYS-FR-042, SYS-FR-144, SYS-QA-017, SYS-QA-108).
- **Allocation:** Inference provider adapters, deployment topology and environment configuration.
- **Verification:** Exercise supported runtime placement configurations and verify connectivity, model discovery and actual inference, capability and failure reporting, isolation and applicable local-only operation.

Containerized local inference on Linux where supported and host-native local runtime on Apple Silicon to evaluate Metal acceleration are candidate placements. Backend and persistence/memory infrastructure may remain container-oriented. Keep runtime connections private to approved deployment boundaries; host-native placement must not require client-facing LAN or public exposure. Evaluate supported container-to-host connectivity and runtime bindings in Section 10. Neither containerization of every runtime nor a specific desktop container product is an application architecture constraint.

#### SYS-QA-161 — Verified hardware compatibility and acceleration

- **Requirement:** Mimir MUST characterize actual local inference and associated model-workload compatibility with the supported hardware and runtime configurations, including supported acceleration where applicable. Acceleration and usable workload capacity MUST NOT be inferred solely from the presence of accelerator hardware.
- **Applicability:** CPU, memory, storage, supported GPU/accelerator resources, local runtime and configured conversational, extraction and embedding models.
- **Rationale:** Prevent misleading deployment expectations and permit informed workload and resource configuration (SYS-QA-013–SYS-QA-017, SYS-QA-026, SYS-QA-149).
- **Allocation:** Local runtime integration, deployment compatibility and resource characterization.
- **Verification:** Execute representative explicitly invoked local workloads on actual supported configurations; record applicable runtime/device placement, resource and compatibility observations and unsupported or unavailable measurements.

A detected accelerator is not proof that a selected runtime/model uses it, fits available resources or performs satisfactorily. Actual runtime observations and controlled benchmark evidence are distinct from hardware inventory. No universal GPU/NPU support, mandatory accelerator, fixed quantitative minimum, independent GPU scheduler or performance equivalence across hardware is established here. Apply the selective characterization policy of Sections 3.1, 3.2 and 3.9; no continual synthetic tests.

#### SYS-QA-162 — Independent workload deployment profiles

- **Requirement:** Mimir MUST support independently configured deployment profiles for its local and remote inference, managed-memory generation and embedding workloads, preserving provider capability validation, owner authorization and explicit local-only operation where selected. A deployment MUST NOT require unnecessary local model resources solely to support workloads configured for remote execution.
- **Applicability:** Conversational and standalone inference, managed-memory extraction/consolidation, embedding and retrieval workloads, local runtime resources and remote provider connections.
- **Rationale:** Permit practical V1 hybrid operation on modest hardware while preserving fully local operation as a first-class capability (SYS-FR-030–SYS-FR-043, SYS-FR-071, SYS-FR-075, SYS-QA-015–SYS-QA-018, SYS-QA-111).
- **Allocation:** Workload configuration, inference and memory adapters, deployment profiles and resource management.
- **Verification:** Exercise supported independently configured workload combinations, compatibility validation, resource provisioning and failure isolation; verify that fully local configurations operate without remote inference or other required external service calls.

Illustrative profiles (subject to actual provider/model compatibility and Section 10 configuration): A — remote conversational inference, local memory generation and local embeddings; B — remote conversational inference and separately configured/authorized remote memory generation, local embeddings; C — fully local inference, memory generation and embeddings. Profile B is contingent on actual integration feasibility and applicable owner provider boundaries; no cross-user credentials or implicit paid fallback. Do not require a large local conversational model merely because a local embedding runtime is needed. Resource characterization and approved consistency constraints on embedding configuration remain applicable.

#### SYS-QA-163 — Reproducible deployment packaging

- **Requirement:** Mimir MUST provide a version-controlled, reproducible deployment definition identifying applicable deployable software, dependencies, runtime configuration requirements and compatible versions. Supported deployments MUST NOT depend on undocumented manual assembly, implicit mutable dependency selection or unrecorded host-specific modifications.
- **Applicability:** Backend packaging, persistence/memory dependencies, inference runtime integration, schema migration tooling and deployment definitions.
- **Rationale:** Enable repeatable single-host installation, environment verification and controlled upgrades (SYS-FR-138–SYS-FR-142, SYS-QA-102, SYS-QA-125).
- **Allocation:** Build/package management, deployment definitions and configuration.
- **Verification:** Reproduce representative deployments from controlled revisions and recorded dependency/configuration inputs; verify intended artifacts and compatible versions are used and prerequisites are explicitly represented.

Container-oriented packaging and Compose remain the original deployment mechanism candidates, to be resolved in Sections 9–10. Container engine selection and approved host-native prerequisites remain downstream. Do not mandate Kubernetes, Terraform or distributed orchestration for reproducible V1 deployment. A pinned version is not itself evidence of compatibility; verify actual supported configurations.

#### SYS-QA-164 — Repeatable installation and prerequisite validation

- **Requirement:** Mimir MUST provide a repeatable installation procedure for supported environments that validates required prerequisites and configuration, explicitly reports incompatibilities or missing resources, and distinguishes successful installation, core service readiness and relevant workload capability availability.
- **Applicability:** Fresh installation, repeated installation, prerequisite checking, dependency startup and explicit model provisioning.
- **Rationale:** Enable predictable backend deployment without undocumented corrective steps or misleading readiness claims (SYS-FR-138–SYS-FR-144, SYS-FR-149–SYS-FR-150, SYS-QA-041, SYS-QA-144).
- **Allocation:** Installation tooling, validation, deployment lifecycle and health inspection.
- **Verification:** Exercise fresh and repeated supported installations and missing/incompatible prerequisites; verify meaningful failure reporting, safe repeatability, preservation of existing state and appropriate readiness/capability information.

Include explicit provisioning of necessary software, dependencies, secrets and model resources according to the selected profile. Verify backend functionality independently of completed user-facing clients. A running service does not establish model availability, remote entitlement or acceptable performance. Do not invoke expensive synthetic benchmarks or billable model tests as routine installation or readiness checks.

#### SYS-QA-165 — Maintainable deployment configuration and secret provisioning

- **Requirement:** Mimir MUST separate portable deployment definitions from validated environment-specific configuration and protected secret provisioning. Configuration and secret handling MUST support reproducible deployment and authorized environment changes without exposing secrets, weakening isolation or implicitly transferring user-owned remote provider credentials.
- **Applicability:** Deployment parameters, dependency endpoints, resource and model policies, deployment secrets and user-specific provider connections.
- **Rationale:** Preserve portability, clarity of configuration ownership and credential/authorization separation (SYS-FR-036–SYS-FR-037, SYS-FR-142–SYS-FR-145, SYS-QA-079–SYS-QA-080, SYS-QA-101).
- **Allocation:** Deployment configuration, secret management, account/provider connection management and validation.
- **Verification:** Instantiate controlled deployment profiles with different validated environment values; inspect versioned artifacts and secret-handling paths; exercise missing or invalid settings and verify applicable isolation and sensitive-data protection.

Record required configuration schema, defaults and environment-specific inputs with appropriate ownership. Keep deployment secrets distinct from per-user credentials, and protect required encryption/recovery material for authorized restoration. Do not include live secrets in version-controlled deployment definitions, test fixtures, logs or ordinary portable templates. Environment transfer follows approved backup/restore and authorization integrity policies, not arbitrary copying or sharing of credentials.

#### SYS-QA-166 — Controlled model resource provisioning

- **Requirement:** Mimir MUST support explicit provisioning and validation of model resources required by selected workload profiles, including applicable model identities, availability and compatibility. Missing or incompatible resources MUST be reported without silently substituting models or implicitly downloading substantial resources during ordinary operation.
- **Applicability:** Local inference and memory/embedding models, runtime model storage, model configuration and deployment setup.
- **Rationale:** Bound resource consumption, establish repeatable model availability and preserve model/embedding compatibility (SYS-FR-038–SYS-FR-042, SYS-FR-075, SYS-FR-144, SYS-QA-017, SYS-QA-067).
- **Allocation:** Runtime/model provisioning, workload configuration and capability validation.
- **Verification:** Exercise explicit provisioning, model presence/absence, incompatible model or embedding settings and normal operation with provisioned resources; verify actionable capability reporting and absence of unrequested model substitution or downloads.

Treat reproducible software/model resources separately from durable user and provider state. Model acquisition and updates are explicit operator-controlled actions; required current embedding/index configuration compatibility and controlled evolution obligations remain applicable. No automatic provider switching, runtime download requirement for every available model, or arbitrary index regeneration.

#### SYS-QA-167 — Internet-independent operation after provisioning

- **Requirement:** Mimir MUST support startup and operation of its fully local deployment profile without internet connectivity after required compatible software, model resources and local dependencies have been provisioned. Required local operation MUST NOT depend on remote authentication, model generation, memory processing, external telemetry or network-based runtime checks.
- **Applicability:** Fully local startup, application authentication, canonical persistence, local inference, managed-memory processing, embeddings and operational inspection.
- **Rationale:** Preserve the approved local-first direction and privacy guarantees independently of remote provider availability (SYS-FR-004, SYS-FR-032, SYS-QA-043, SYS-QA-083).
- **Allocation:** Deployment lifecycle, local provider configuration, dependency readiness and network boundaries.
- **Verification:** Provision a supported local configuration, remove external connectivity, then exercise startup, authentication, conversational/standalone local inference, applicable memory processing/retrieval and operational workflows; verify no required external service access or hidden fallback.

Initial installation may explicitly acquire software and models through authorized channels; explicit updates may use internet connectivity. V1 does not require a fully air-gapped installation distribution or every optional remote capability to remain available offline. Keep remote failures isolated from independent local capabilities.

#### SYS-QA-168 — Separation of deployable software and durable state

- **Requirement:** Mimir MUST distinguish replaceable deployment/software artifacts and provisionable model resources from durable canonical application state, provider-managed state and required recovery information. Ordinary supported reinstallation, software replacement and removal procedures MUST preserve durable state and its applicable protections.
- **Applicability:** Backend software, migration artifacts, runtime/model resources, durable databases, provider-owned persistence and required configuration/recovery material.
- **Rationale:** Enable safe repeatable deployment and recovery under the approved non-destructive V1 lifecycle (D01-25, SYS-FR-123, SYS-FR-130–SYS-FR-137, SYS-FR-140–SYS-FR-141, SYS-QA-068–SYS-QA-070).
- **Allocation:** Persistent storage topology, packaging and deployment lifecycle.
- **Verification:** Populate representative durable conversation and memory state and retained execution evidence; exercise supported software reinstallation/replacement and removal lifecycle; verify complete required persistence, isolation and recoverability.

Explicitly identify durable storage and lifecycle ownership rather than relying on transient container filesystems or unrecorded host locations. Preserve provider-specific required state, applicable compatible configuration, authorization protection and unresolved obligations. Do not conflate replaceable software resources or bounded approved operational cleanup with destructive user-data removal. Normal deployment commands must not implicitly wipe durable data.

#### SYS-QA-169 — Controlled cross-environment data portability

- **Requirement:** Mimir MUST support controlled transfer of required durable application and managed-memory state between explicitly supported compatible source and target deployment environments. Transfers MUST preserve or validate applicable data identity, integrity, confidentiality, authorization, provider compatibility and recoverability before normal operation resumes.
- **Applicability:** Supported host/environment migration, canonical persistence, provider-managed state, required recovery and compatibility metadata, and protected configuration.
- **Rationale:** Enable migration to future suitable self-hosting hardware without dependence on the initial host (SYS-FR-081, SYS-FR-130–SYS-FR-137, SYS-QA-052, SYS-QA-069–SYS-QA-070, SYS-QA-113–SYS-QA-114).
- **Allocation:** Backup/restoration, data portability, deployment topology and migration verification.
- **Verification:** Exercise representative approved source/target transfers using coordinated backup/restoration or an approved migration mechanism; validate completeness, compatibility, authorized access, canonical and provider state and recovery of outstanding obligations before accepting the target as operational.

A Linux-to-Apple-Silicon migration using a coordinated, protected, on-demand backup and validated restoration is a candidate scenario subject to supported configuration evidence and Section 10.1 disposition. Validate required schemas, provider-owned data, configuration/embedding metadata, necessary encryption/recovery material and restored authorization. Preserve approved invalidation of restored sessions, credential/connection revalidation and ambiguous execution/ingestion recovery controls. No universal raw volume-copy compatibility, live cross-host transfer, arbitrary provider-state conversion or automatic archive replay is implied.

#### SYS-QA-170 — Controlled and recoverable deployment upgrades

- **Requirement:** Mimir MUST provide controlled and recoverable upgrade procedures for supported software, schema and dependency transitions. Upgrade compatibility, prerequisites, required protection of durable state, validation and recovery procedures MUST be explicit, including failure handling before normal operation resumes.
- **Applicability:** Backend releases, database and memory-provider dependencies, schema migrations, runtime upgrades and compatible model-resource transitions.
- **Rationale:** Avoid silent state corruption, unsupported upgrade combinations or irrecoverable deployment failures (SYS-FR-137, SYS-FR-140–SYS-FR-141, SYS-FR-154, SYS-QA-052, SYS-QA-070, SYS-QA-117).
- **Allocation:** Release and migration management, backup/restoration, dependency compatibility and deployment lifecycle.
- **Verification:** Exercise representative fresh installation, supported upgrade and induced upgrade failure; validate resulting state, compatibility, appropriate failure containment and the documented recovery procedure.

Retain forward-only schema evolution as the original candidate approach; resolve technology and exact migration policies in Sections 7, 9–11 and backend SDD. Define supported source/target versions and compatibility boundaries, including explicit treatment of major dependency/provider transitions. Recovery may require controlled restoration from a compatible backup and prior software; do not assume arbitrary in-place rollback, automatic downgrade, or zero-downtime migration.

#### SYS-QA-171 — Safe deployment lifecycle and isolation

- **Requirement:** Mimir MUST preserve approved network, security, persistence and execution lifecycle boundaries during supported installation, startup, operation, shutdown, maintenance, upgrade and restoration. Deployment topology and lifecycle procedures MUST prevent unintended exposure of supporting infrastructure or ordinary lifecycle operations that compromise durable accepted work.
- **Applicability:** Backend, canonical persistence, managed-memory and local inference dependencies, runtime placement, service configuration and operator lifecycle controls.
- **Rationale:** Ensure that platform or lifecycle differences do not weaken the single-host loopback-only security model or durable execution and recovery obligations (D01-22, D01-24, SYS-FR-103, SYS-FR-147–SYS-FR-150, SYS-QA-048, SYS-QA-051, SYS-QA-073, SYS-QA-088).
- **Allocation:** Deployment topology, network/security configuration, service lifecycle and recovery.
- **Verification:** Exercise supported lifecycle transitions, network isolation and dependency/runtime placement; verify loopback-only client-facing inbound access, restricted infrastructure connectivity, compatible startup/readiness and preservation of execution and recovery evidence.

Use approved core readiness and capability-aware reporting, controlled shutdown, authorized maintenance and validated restoration. Host-native runtime or container-to-host communication must preserve private service boundaries. Explicit remote outbound inference remains distinct from inbound exposure. No LAN/public ingress, shared credentials, implicit relaxation of persistence protection or bypass of restored authorization checks.

#### SYS-QA-172 — Proportionate deployment infrastructure

- **Requirement:** Mimir MUST use a proportionate single-host V1 deployment architecture whose required deployable units and supporting infrastructure are justified by approved capabilities, security, persistence, recovery and resource needs. Additional deployment or coordination infrastructure MUST NOT be required solely to anticipate future distributed hosting or agentic extensions.
- **Applicability:** Backend service, relational persistence, memory integration/indexing, local inference runtime, migration mechanisms and supporting deployment infrastructure.
- **Rationale:** Retain economical self-hosting, operational simplicity and independently replaceable components without unnecessary infrastructure overhead (D01-23–D01-24, SYS-QA-014, SYS-QA-025, SYS-QA-027, SYS-QA-100, SYS-QA-118).
- **Allocation:** System decomposition, technology selection and deployment architecture.
- **Verification:** Review the deployable unit and dependency inventory against actual allocated requirements, and exercise representative single-host installation, operation and recovery; review resource and operational overhead against approved characterization policy.

The illustrative inventory is Mimir backend, relational persistence (PostgreSQL candidate), Mem0 integration, vector storage as required by the validated memory provider (Qdrant candidate), local inference runtime (Ollama candidate) and a schema migration mechanism (Flyway candidate). This is not a fixed count of processes or containers. Mem0 placement is determined by its integration and ownership design, not an assumed independent mandatory service. No mandatory external connection pooler, separate message broker, vault, service mesh, full-stack monitoring system, Kubernetes cluster or cloud provisioning framework; justify any proposed new dependency against actual need and obtain applicable owner approval. Preserve real isolation and durability guarantees rather than removing necessary controls in the name of simplicity.

#### SYS-QA-173 — Operational documentation and deployment comprehensibility

- **Requirement:** Mimir MUST maintain authoritative, task-oriented operational documentation identifying supported deployment prerequisites, configuration ownership, installation, model provisioning, service operation, upgrades, backup/restoration, supported environment migration and failure recovery procedures. Documentation MUST enable an authorized operator and bounded implementation/review agents to identify applicable procedures and their prerequisites, outcomes and limitations.
- **Applicability:** Supported deployment environments, runtime and dependency configuration, installation/maintenance tooling and operating procedures.
- **Rationale:** Enable repeatable operation and independent verification without relying on undocumented operator knowledge or excessive agent context (SYS-FR-155, SYS-QA-103–SYS-QA-104, SYS-QA-139).
- **Allocation:** Operations and deployment documentation, architecture/SDD traceability and release governance.
- **Verification:** Review documentation against configured and implemented procedures; execute representative documented operator workflows in supported verification environments; verify relevant constraints, actionable errors and recovery guidance.

Use modular, discoverable runbooks with explicit prerequisites, commands or canonical tooling references, expected outcomes, evidence and authorized recovery steps. Distinguish confirmed procedures from candidate or unsupported options. Update affected runbooks with relevant deployment changes. Do not require exhaustive tutorials or duplicate canonical configuration/contracts.

#### SYS-QA-174 — Reproducible deployment compatibility verification

- **Requirement:** Mimir MUST provide reproducible verification of its supported deployment combinations and lifecycle procedures using appropriate actual operating environments, dependencies and runtime configurations. Compatibility evidence MUST identify the applicable platform, versions, workload profile and exercised behavior, and MUST distinguish actual verification from unsupported or unverified claims.
- **Applicability:** Supported environment matrix, packaging, installation, local/runtime integration, model provisioning, upgrade, restore, network isolation and deployment documentation.
- **Rationale:** Establish demonstrable portability and lifecycle reliability without making every routine code change incur the full platform/benchmark matrix (SYS-QA-125, SYS-QA-127–SYS-QA-131, SYS-QA-134–SYS-QA-140).
- **Allocation:** Deployment verification, controlled release evidence and architectural conformance.
- **Verification:** Execute selected installation and deployment smoke workflows, actual runtime/provider checks, configuration validation, supported upgrade/restore and relevant end-to-end scenarios on applicable environments; review coverage, documented limitations and traceable evidence for release support claims.

Apply Section 3.9 impact- and risk-based selection and escalation. A packaging/configuration change selects affected build/install/smoke and validation checks; a runtime or model integration change selects relevant actual workload compatibility checks; a migration change selects applicable persistence, upgrade and restoration checks. Complete applicable supported-platform verification at release gates, with targeted invocations and valid exact-scope evidence reuse according to approved policy. A cross-compiled image, simulated hardware or successful source build alone does not establish actual deployment/workload compatibility. Real-provider invocation and benchmarks remain explicitly controlled and selectively invoked.

#### 3.11 illustrative deployment and portability scenarios

| Representative scenario | Expected response |
|---|---|
| Linux installation with remote chat and local memory/embeddings | Provision and validate required profile dependencies, not an unused large local conversational model. |
| Apple Silicon self-hosting | Candidate supported backend/persistence placement with validated appropriate local runtime and actual inference compatibility; document any limitations or unresolved support. |
| Fully local profile after provisioning, internet unavailable | Startup and applicable local functionality remain available; no external dependency or fallback required. |
| Model resource absent | Affected capability is reported as unavailable or invalid, with explicit provisioning guidance. |
| Reinstall or replace software | Preserve classified durable data, provider state and required recovery information. |
| Transfer to a compatible new host | Controlled protected transfer and validated restoration, access and state checks before operation. |
| Dependency upgrade fails | Contain failure, report actionable state and use documented compatible recovery. |
| Unverified host or accelerator | Report limitation; no claim of supported performance or acceleration. |

These scenarios illustrate approved requirements, not actual verification results, a supported matrix, final technology selections or new functional obligations.

#### 3.11 exclusions and downstream decisions

No native Windows V1 support, universal operating system/processor/accelerator/model or persistence-engine support, air-gapped installation bundle, arbitrary lossless provider migration, live cross-host migration, automated infrastructure failover, zero-downtime upgrades, mandatory cloud provisioning or Kubernetes, required LAN/public access, or completed CLI/web prerequisite for backend installation. Future cloud/family hosting would require explicit reconsideration of security, network, operational, deployment and provider boundaries; changing a packaging definition alone is not sufficient.

| Concern | Assigned design boundary |
|---|---|
| Packaging/runtime and dependency selection | Sections 9 and 10; scope and rationale in Section 9.9. |
| Supported environment matrix, CPU architecture and actual feasibility | Section 10.1; explicit owner disposition of unverified targets. |
| Runtime placement, deployable units, network and persistence topology | Sections 10.2–10.5; Sections 7–8 and backend SDD. |
| Workload profiles, hardware acceleration and characterized resource bounds | Sections 10.6–10.7, 3.1–3.3 and 13. |
| Configuration, isolation, secret provisioning and lifecycle | Sections 10.8–10.10, 8 and backend SDD. |
| Installation, supported upgrades, controlled transfer and restoration | Sections 7, 10–11, particularly 11.6–11.7, and backend SDD. |
| Future deployment evolution | Section 12.5, with approved V1 exclusions preserved. |
| Supported-platform verification, selection and acceptance evidence | Section 13 and backend SDD/implementation governance. |

All seventeen requirements SYS-QA-158–SYS-QA-174 are owner-approved without additional considerations. The V1 architecture retains simple single-host, independently configurable hybrid and fully local operation, validated platform-appropriate runtime placement, protected and portable durable state, controlled installation/upgrades/recovery and independently verifiable backend deployment. The exact supported platform matrix, hardware and dependency versions, technology selection, packaging and runtime placement, configuration/schema, migration and recovery mechanisms, runbooks, and compatibility evidence remain downstream. Preserve approved Sections 1–2 and 3.1–3.10, D01-25, provider substitution boundaries, SRP and controlled verification. These approvals do not authorize implementation or imply actual environment compatibility.

Proceed to Section 3.12 — Architectural constraints, assigning SYS-CON-001 as the first mandatory system constraint identifier.

### 3.12 Architectural constraints

**Status:** Approved (SYS-CON-001–SYS-CON-023; owner review 2026-12-27). These constraints consolidate approved architectural boundaries, with explicit traceability to their drivers. Detailed component allocation, enforcement mechanisms, technology selections, quantitative thresholds and conformance evidence remain downstream.

#### Scope and reconciliation

Architectural constraints establish mandatory boundaries within which the functional and quality requirements MUST be satisfied. A solution that satisfies an individual functional requirement while violating an approved architectural constraint is not conformant, even where its functional tests pass. Constraints MUST NOT be weakened or waived through implementation discretion; changes require applicable architectural change control under Section 0 and Phase 0 governance.

These SYS-CON identifiers are system-level constraints, not replacements for, or independent competing specifications of, the underlying SYS-FR and SYS-QA requirements. Preserve applicability, qualifications and approved dispositions in those requirements; cross-reference them when implementing and verifying constraints. Section 13 will establish the detailed allocation and traceability relationships. No new functionality, technology selection, numerical limit or implementation authorization follows from consolidating these constraints.

| Specification category | Role | Illustration |
|---|---|---|
| SYS-FR | Functional requirement | Support conversation branching. |
| SYS-QA | Quality attribute requirement | Preserve committed history. |
| SYS-CON | Mandatory architectural constraint | Do not modify committed historical messages in place. |
| SYS-ARCH | Architectural structural requirement | Allocate responsibilities to defined components. |
| SYS-INV | System invariant | At most one nonterminal inference execution per conversation. |

The SYS-ARCH and SYS-INV illustrations are not newly assigned identifiers.

Retain original Mimir design intent where consistent with the revised approved baseline; reconcile the original single-host local-only topology with first-class local and remote inference, while retaining loopback-only client ingress. Preserve per-user isolation, immutable conversation revisions, asynchronous memory ingestion, independent review and human merge authorization. Retain OOP-first and composition-first design direction with explicit SRP enforcement, and the revised targeted risk-based verification policies. Original deletion fences and cross-store user-data purge mechanisms are superseded by D01-25. Historical PostgreSQL 18, Flyway and Ollama remain technology candidates; Mem0 is the selected initial managed-memory provider subject to compatibility verification. Do not elevate particular languages, versions, frameworks, storage representations or deployment tooling to approved selections by implication.

#### Product and deployment boundaries

#### SYS-CON-001 — Mandatory V1 scope boundaries

- **Requirement:** Mimir V1 MUST remain within the approved product capabilities and explicit exclusions. Implementation MUST NOT introduce deferred capabilities or infrastructure solely in anticipation of future requirements.
- **Applicability:** All system components, integrations and implementation deliverables.
- **Rationale:** Prevent scope creep and speculative development.
- **Allocation:** System architecture, downstream SDDs and implementation governance.
- **Verification:** Review component responsibilities, dependencies and implementation changes against the approved V1 scope.
- **Traceability:** D01-09, D01-19–D01-20, D01-24–D01-25, SYS-QA-119–SYS-QA-120.

Prohibited premature implementation includes agent harnesses and skill execution, autonomous agent workflows and MCP integrations, general-purpose RAG and document ingestion, multimodal interaction, cloud-hosted family services, and advanced custom memory-management capabilities. Retain all approved Section 1 exclusions. Architectural accommodation of future extensions remains permitted; implementing those extensions does not.

#### SYS-CON-002 — Single-host and proportionate infrastructure

- **Requirement:** Mimir V1 MUST operate as a self-contained, single-host deployment. Required infrastructure MUST be justified by approved architectural requirements.
- **Applicability:** Deployment topology, persistence, execution coordination and supporting infrastructure.
- **Rationale:** Minimize operational complexity and infrastructure resource consumption.
- **Allocation:** Technology and deployment architecture.
- **Verification:** Verify that the complete backend deployment can operate on one supported host without distributed coordination infrastructure.
- **Traceability:** D01-24, SYS-QA-014, SYS-QA-027, SYS-QA-100, SYS-QA-172.

| Permitted architectural direction | Excluded V1 direction |
|---|---|
| Multiple cooperating local processes | Distributed application clusters |
| Local containers and host-native runtimes | Kubernetes orchestration |
| Bounded application-managed connection pools | Unjustified external database poolers |
| Durable database-backed work coordination | Unjustified distributed message brokers |
| Lightweight operational telemetry | Mandatory enterprise monitoring stacks |

Single-host deployment does not require every component to run within the same process or container. The table illustrates permitted directions rather than approving specific mechanisms or dependencies.

#### SYS-CON-003 — Loopback-only client ingress

- **Requirement:** Mimir V1 MUST restrict client-facing inbound network access to the deployment host's loopback interface. Supporting infrastructure MUST remain within approved private communication boundaries.
- **Applicability:** Backend endpoints, databases, memory services, inference runtimes and administrative interfaces.
- **Rationale:** Limit the system's externally accessible attack surface.
- **Allocation:** Network and deployment security architecture.
- **Verification:** Inspect network bindings and exercise access from authorized local and unauthorized external network locations.
- **Traceability:** D01-22, SYS-QA-073, SYS-QA-160, SYS-QA-171.

Outbound communication with selected authorized remote inference providers remains permitted. Loopback-only ingress does not mean local-only inference.

#### SYS-CON-004 — First-class local and remote inference

- **Requirement:** Mimir MUST support both local and remote inference as first-class capabilities through the same application architecture. Fully local operation MUST NOT require remote provider credentials, remote model execution or internet connectivity after provisioning.
- **Applicability:** Conversational inference, standalone inference, memory generation and embedding workloads.
- **Rationale:** Preserve data sovereignty, hardware flexibility and inference independence.
- **Allocation:** Inference integration, managed-memory integration and deployment profiles.
- **Verification:** Demonstrate representative hybrid and fully local operating profiles, including fully local operation without internet connectivity.
- **Traceability:** D01-10, D01-12, D01-14, SYS-FR-030–SYS-FR-035, SYS-FR-042, SYS-QA-167.

Neither local nor remote inference may be implemented as an architecturally secondary path. Subscription-backed inference remains subject to officially authorized integration feasibility. Usage-based remote inference remains a required V1 capability. Preserve the applicable workload capability and configuration limitations in Sections 2.3, 2.5 and 3.11; no assumption of equal provider behavior or identical performance.

#### Security, identity and trust boundaries

#### SYS-CON-005 — User-owned remote provider authorization

- **Requirement:** Remote inference MUST execute through the owning user's configured and authorized provider connection. Mimir MUST NOT implicitly share provider credentials, transfer data to an alternative provider, or switch billing arrangements following provider failure or quota exhaustion.
- **Applicability:** All remote model workloads.
- **Rationale:** Preserve individual provider ownership, privacy and cost control.
- **Allocation:** Provider connection management, model selection and inference execution.
- **Verification:** Exercise multiple user-owned provider connections, revoked credentials, exhausted usage allowances and provider failures.
- **Traceability:** D01-12–D01-13, SYS-FR-013, SYS-FR-036–SYS-FR-043.

A user's selection of their authorized remote provider establishes the applicable data-transfer boundary. No additional per-request data-transfer consent mechanism is required. The owner-scoped applicable information, selected connection, authorization and explicit fallback boundaries in Section 2.3 remain binding.

#### SYS-CON-006 — Mandatory multi-user isolation

- **Requirement:** All user-owned resources and operations MUST remain within authenticated ownership and authorization boundaries. Authorization MUST be enforced by the backend and applicable persistence and provider boundaries, independently of client behavior.
- **Applicability:** Users, projects, conversations, messages, memories, provider connections, executions and operational evidence.
- **Rationale:** Establish multi-user isolation as a foundational architectural property.
- **Allocation:** Identity, authorization, persistence, memory integration and execution management.
- **Verification:** Attempt unauthorized discovery, retrieval, mutation and execution using valid resource identifiers belonging to another user.
- **Traceability:** D01-11, SYS-FR-001–SYS-FR-004, SYS-FR-013, SYS-QA-074–SYS-QA-078, SYS-QA-087.

Client-side filtering, trusting a user-supplied ownership identifier, assuming loopback access establishes identity and assuming administrators have unrestricted application-level access to private user resources are not acceptable substitutes for authorization enforcement. Mimir authentication remains independent of external provider identity.

#### SYS-CON-007 — Protected information and credential boundaries

- **Requirement:** Credentials, deployment secrets, personal information and diagnostic information MUST be handled within their approved confidentiality and access boundaries. Operational convenience MUST NOT justify exposing protected information through configuration, logging, telemetry or unrestricted administrative interfaces.
- **Applicability:** Persistent storage, external communications, operational diagnostics, backups and deployment configuration.
- **Rationale:** Prevent disclosure through secondary system mechanisms.
- **Allocation:** Security architecture, configuration management, persistence and observability.
- **Verification:** Inspect protected storage and operational outputs, exercise restricted access and verify applicable communications and backup protection.
- **Traceability:** SYS-QA-079–SYS-QA-086, SYS-QA-152–SYS-QA-154, SYS-QA-165.

No new encryption technology selection; define the applicable mechanisms in Sections 8 and 9.

#### Information architecture and provider boundaries

#### SYS-CON-008 — Independent provider substitution boundaries

- **Requirement:** Inference providers and managed-memory providers MUST be independently replaceable through their respective explicit, provider-neutral integration boundaries. Provider-specific objects, SDK dependencies and internal storage representations MUST NOT become mandatory dependencies of core application behavior or public client contracts.
- **Applicability:** Local inference, remote inference and managed-memory integration.
- **Rationale:** Preserve composability and independent technological evolution.
- **Allocation:** Component architecture and provider integration contracts.
- **Verification:** Review dependency relationships and demonstrate provider substitution through representative compatible implementations or controlled substitutes.
- **Traceability:** D01-23, SYS-FR-030, SYS-FR-063, SYS-QA-093, SYS-QA-108–SYS-QA-114.

```mermaid
flowchart TD
    A["Mimir application components: conversation, context and execution management"]
    A --> I["Inference boundary"]
    A --> M["Managed-memory boundary"]
    I --> IA["Local and remote adapters"]
    M --> MA["Managed-memory adapters"]
    IA --> IP["Ollama, OpenAI or other compatible providers"]
    MA --> MP["Mem0 or future compatible memory framework"]
```

Conceptual dependency boundaries, not a final component or interface specification or approval of the candidate providers. Independently replaceable does not mean providers must implement a shared generic abstraction, support hot swapping or offer identical capabilities.

#### SYS-CON-009 — Explicit and non-overlapping information authority

- **Requirement:** Each architecturally significant category of information MUST have an explicitly designated authoritative owner. Mimir MUST NOT establish competing authoritative representations or duplicate provider-owned memory-management responsibilities.
- **Applicability:** Conversation archives, managed memories, working context and execution state.
- **Rationale:** Prevent consistency problems arising from competing sources of truth.
- **Allocation:** Information architecture and component responsibility allocation.
- **Verification:** Review information ownership mappings and verify that changes to authoritative state occur through the responsible component or provider boundary.
- **Traceability:** D01-17, SYS-FR-064–SYS-FR-065, SYS-QA-055, SYS-QA-065–SYS-QA-066.

| Information category | Authoritative owner |
|---|---|
| Conversation archive | Mimir |
| Execution lifecycle | Mimir |
| User identity and authorization | Mimir |
| Managed memories | Managed-memory provider |
| Working-context assembly | Mimir |
| Provider-specific model execution | Selected inference provider |

Mem0 remains the selected initial memory provider, subject to feasibility verification. Mimir must not implement a parallel custom memory engine or bypass Mem0's encapsulated ownership of managed-memory persistence and mutation. Provider-specific generation behavior does not make the provider authoritative for the Mimir execution lifecycle or canonical result.

#### SYS-CON-010 — Immutable committed conversation history

- **Requirement:** Committed canonical conversation content MUST NOT be modified in place. Historical message editing, assistant response regeneration and conversation branching MUST preserve previously committed history and exact inherited history semantics.
- **Applicability:** Canonical user and assistant messages and branch histories.
- **Rationale:** Preserve historical fidelity, provenance and consistency.
- **Allocation:** Conversation management and canonical persistence.
- **Verification:** Exercise editing, regeneration and nested branching; verify that original committed histories remain unchanged.
- **Traceability:** SYS-FR-020–SYS-FR-025, SYS-QA-057–SYS-QA-059.

No specific database schema or revision identifier structure is mandated; these remain downstream information architecture and SDD decisions.

#### SYS-CON-011 — Non-destructive V1 user-data lifecycle

- **Requirement:** Mimir V1 MUST NOT implement application-level permanent deletion of canonical conversation history, persistent user accounts and their associated persistent data, or individual managed-memory records.
- **Applicability:** Conversation archives, persistent user accounts and managed memories.
- **Rationale:** Avoid unnecessary cross-store deletion, purge and consistency management in V1.
- **Allocation:** Data lifecycle, administration and managed-memory integration.
- **Verification:** Review interfaces and persistence operations for prohibited destructive functionality and validate reversible lifecycle operations.
- **Traceability:** D01-25, SYS-FR-022, SYS-FR-029, SYS-FR-076, SYS-QA-068.

Conversation archiving/restoration, account disablement/reactivation, provider-managed memory correction/consolidation, empty-project deletion, credential removal/session revocation and approved operational-state expiration/cleanup remain permitted. This constraint must not be interpreted as requiring an immutable managed-memory provider. Preserve D01-25 in full, including the five deferred functional requirement identifiers.

#### SYS-CON-012 — Controlled working-context and instruction boundaries

- **Requirement:** Working context MUST be assembled according to approved ownership, instruction precedence, model capability and context-budget policies. Untrusted conversation or memory content MUST NOT acquire privileged instruction or execution authority.
- **Applicability:** Conversational inference, standalone inference and applicable memory-model workloads.
- **Rationale:** Preserve context integrity and prevent untrusted AI content from bypassing application policy.
- **Allocation:** Context management, inference integration and security architecture.
- **Verification:** Exercise conflicting instructions, untrusted retrieved memories, unauthorized sources and insufficient context capacity.
- **Traceability:** SYS-FR-048–SYS-FR-062, SYS-QA-064, SYS-QA-085.

Retrieved memory cannot override higher-priority application instructions. Mandatory input cannot be silently discarded. Model output cannot itself authorize privileged system operations. Missing optional context must be handled according to the approved degradation policy.

#### SYS-CON-013 — Standalone inference isolation

- **Requirement:** Standalone inference MUST NOT create persistent conversation history or managed-memory ingestion obligations. It MUST use the canonical execution architecture and retain only the approved bounded operational state.
- **Applicability:** Authenticated one-shot inference.
- **Rationale:** Preserve explicit separation between temporary inference and durable conversational knowledge.
- **Allocation:** Execution management, context management and data lifecycle.
- **Verification:** Complete, interrupt, cancel and recover standalone executions while verifying that no conversation archive or memory-ingestion records are created.
- **Traceability:** D01-18, SYS-FR-053, SYS-FR-067, SYS-FR-082, SYS-FR-124.

Standalone inference may retrieve authorized existing memories. It is not equivalent to zero-retention or incognito inference.

#### Execution, integrity and operational boundaries

#### SYS-CON-014 — Durable and transactional execution integrity

- **Requirement:** Execution acceptance and successful finalization MUST preserve their approved atomic consistency boundaries. Provisional output, transport acknowledgement or provider-reported completion MUST NOT independently constitute authoritative successful execution.
- **Applicability:** Conversational and standalone inference.
- **Rationale:** Prevent inconsistent execution state, orphaned messages and lost memory-processing obligations.
- **Allocation:** Execution management and canonical persistence.
- **Verification:** Inject failures and concurrent execution attempts at acceptance and finalization boundaries.
- **Traceability:** SYS-FR-083–SYS-FR-086, SYS-FR-091–SYS-FR-092, SYS-QA-060–SYS-QA-063.

For successful eligible conversational inference, the canonical assistant message, successful terminal execution state and durable memory-ingestion obligation MUST commit or roll back together within the one approved atomic canonical persistence boundary. This retains Section 3.5 ACID/transaction-guarantee policy. Transactional correctness is mandatory within the canonical consistency boundary; a distributed ACID transaction spanning Mimir and Mem0 is not required. Exact realization remains downstream; preserve the applicable accepted-operation and standalone finalization obligations.

#### SYS-CON-015 — Explicit execution and concurrency boundaries

- **Requirement:** Concurrent operations MUST preserve the approved conversation, execution and managed-memory ownership invariants. Execution claims MUST prevent stale or competing workers from establishing duplicate authoritative results.
- **Applicability:** Inference scheduling, conversation mutations, background work and memory processing.
- **Rationale:** Preserve integrity under concurrent usage without unnecessarily serializing independent workloads.
- **Allocation:** Execution coordination and persistence.
- **Verification:** Exercise concurrent submissions, competing execution claims, expired worker ownership and concurrent memory processing.
- **Traceability:** SYS-FR-026, SYS-FR-069, SYS-FR-087–SYS-FR-088, SYS-FR-099, SYS-QA-030–SYS-QA-037.

| Resource | Concurrency constraint |
|---|---|
| Individual conversation | At most one nonterminal inference execution. |
| Independent conversations | May execute concurrently within approved capacity limits. |
| Standalone executions | May execute independently within capacity limits. |
| Individual user's managed-memory mutations | Consistent ordering and no conflicting concurrent mutations. |
| Different users' managed-memory mutations | May proceed concurrently within approved capacity limits. |

Exact locking, transaction, claim and worker-coordination mechanisms remain downstream decisions.

#### SYS-CON-016 — Asynchronous managed-memory ingestion

- **Requirement:** Managed-memory ingestion MUST be durably coordinated and executed independently of conversational response completion. Only eligible committed conversational turns may create new ingestion obligations.
- **Applicability:** Conversation finalization, background processing and managed-memory integration.
- **Rationale:** Preserve responsive conversational interaction while ensuring reliable memory processing.
- **Allocation:** Execution management and managed-memory processing.
- **Verification:** Complete an eligible conversation turn while memory processing is delayed or unavailable; verify durable ingestion evidence and subsequent recoverability.
- **Traceability:** D01-17, SYS-FR-067–SYS-FR-071, SYS-FR-092, SYS-QA-050, SYS-QA-066.

```mermaid
flowchart TD
    C["Commit completed conversation turn including durable ingestion obligation"]
    C --> R["Conversation complete; authoritative result available to client"]
    C --> B["Background memory extraction and consolidation"]
    B --> M["Provider-managed memory outcome"]
```

Memory processing does not block successful conversation completion. Provider-managed memory may therefore be eventually consistent with recently completed conversations. A successful provider outcome may include no memory change; retain the approved eligibility, ordering, reconciliation and availability policies.

#### SYS-CON-017 — Safe external side-effect reconciliation

- **Requirement:** Mimir MUST NOT automatically repeat externally executed operations when their prior outcome is ambiguous and repetition could duplicate generation, charges or managed-memory mutations. Unresolved execution evidence MUST be preserved until safe disposition is established.
- **Applicability:** Model inference, managed-memory ingestion, interrupted execution and recovery.
- **Rationale:** Prevent unsafe replay across component and external provider boundaries.
- **Allocation:** Execution recovery, provider integration and background reconciliation.
- **Verification:** Simulate connection interruption, ambiguous external responses and restarted workers; verify bounded safe retries and absence of blind replay.
- **Traceability:** SYS-FR-046, SYS-FR-070, SYS-FR-096–SYS-FR-100, SYS-QA-049–SYS-QA-050.

A provider request that returned no visible output is not necessarily a request that never executed. Do not assume exactly-once execution guarantees from external providers.

#### SYS-CON-018 — Bounded operational resource consumption

- **Requirement:** Runtime concurrency, transient queues, connection usage, retry behavior and ordinary operational-state retention MUST be explicitly bounded. Resource limits and cleanup mechanisms MUST NOT compromise canonical data integrity or discard unresolved obligations.
- **Applicability:** Application processes, database connections, provider integration, execution management and telemetry.
- **Rationale:** Maintain safe and economical operation on limited single-host hardware.
- **Allocation:** Resource management, execution coordination and operational lifecycle.
- **Verification:** Exercise saturation, downstream dependency failure, storage pressure and cleanup eligibility.
- **Traceability:** SYS-FR-088, SYS-FR-124–SYS-FR-128, SYS-QA-016–SYS-QA-022, SYS-QA-032–SYS-QA-033.

Architectural violations include unbounded task creation, unlimited retry loops, unbounded accumulation of streaming data in memory, unrestricted database connection creation, and deleting unresolved execution records to reduce storage consumption. Specific numerical resource limits will be established through characterization and subsequent architectural decisions; preserve approved retention and safe cleanup policies.

#### SYS-CON-019 — Controlled and data-preserving deployment lifecycle

- **Requirement:** Installation, shutdown, upgrade, backup, restoration and supported environment migration MUST preserve approved durable information, authorization integrity and execution recovery obligations. Ordinary deployment lifecycle operations MUST NOT implicitly destroy persistent user data.
- **Applicability:** Backend software, persistence infrastructure, managed-memory provider state and deployment configuration.
- **Rationale:** Preserve user information independently of the software installation and hosting environment.
- **Allocation:** Deployment, operations, persistence and recovery architecture.
- **Verification:** Exercise representative reinstallations, upgrades and coordinated backup/restoration workflows, including failure conditions.
- **Traceability:** SYS-FR-130–SYS-FR-141, SYS-QA-052, SYS-QA-069–SYS-QA-070, SYS-QA-168–SYS-QA-171.

A restored deployment must not automatically reinstate stale session credentials, obsolete provider authorization or unsafe executable work. Coordinated on-demand backup and restoration remain the V1 scope; distributed failover, scheduled backup orchestration and point-in-time recovery remain excluded.

#### Software structure and implementation governance

#### SYS-CON-020 — Canonical backend and independent client boundaries

- **Requirement:** Mimir MUST expose one canonical backend interface for system functionality. Clients MUST NOT independently implement authoritative conversation management, inference orchestration, authorization or managed-memory behavior.
- **Applicability:** Current backend and future CLI/TUI, web and other compatible clients.
- **Rationale:** Prevent duplication of application behavior across clients.
- **Allocation:** System decomposition and integration architecture.
- **Verification:** Review client dependencies and demonstrate backend functionality independently of completed client applications.
- **Traceability:** D01-19, SYS-FR-104–SYS-FR-121, SYS-QA-115–SYS-QA-116.

The canonical interface is shared conceptually across clients, irrespective of the languages or frameworks used by those clients. REST and SSE remain the original integration technology candidates for Section 6.

#### SYS-CON-021 — Single responsibility and controlled dependency relationships

- **Requirement:** Mimir MUST preserve explicit component responsibilities, approved dependency direction and the Single Responsibility Principle. Production modules and classes MUST NOT accumulate unrelated responsibilities or bypass designated architectural boundaries.
- **Applicability:** All architectural components and backend production software.
- **Rationale:** Prevent architectural degradation introduced by incremental agent-generated implementations.
- **Allocation:** System decomposition, backend SDD, coding standards and architectural fitness verification.
- **Verification:** Review component responsibility specifications, actual dependency relationships and affected production modules and classes.
- **Traceability:** SYS-QA-091–SYS-QA-100, SYS-QA-106.

| Prohibited behavior | Appropriate architectural response |
|---|---|
| Adding SQL execution to a transport handler | Delegate to the responsible application and persistence components. |
| Embedding provider SDK calls throughout application services | Use the designated provider integration boundary. |
| Creating a general-purpose manager for unrelated operations | Allocate distinct cohesive responsibilities. |
| Duplicating authorization checks with independent policies | Use the canonical authorization mechanism. |
| Introducing hidden global service dependencies | Use explicit, controlled component dependencies. |
| Introducing a design pattern solely because it is available | Justify the abstraction against an actual architectural need. |

This constraint does not impose one-method classes, one-class-per-file conventions or excessive abstraction. OOP-first, composition-first development remains the preferred backend direction from the original design. Concrete coding conventions and justified exceptions will be specified in the backend SDD. Preserve the explicit mandatory SRP interpretation of SYS-QA-091.

#### SYS-CON-022 — Authoritative design and bounded implementation autonomy

- **Requirement:** Implementation MUST conform to the approved SAD, applicable SDDs, canonical contracts and authorized architectural decisions. Agents MUST NOT resolve architectural ambiguity by inventing requirements, modifying protected designs or independently selecting unapproved architecturally significant technologies.
- **Applicability:** Design, implementation, orchestration and review agents.
- **Rationale:** Ensure that architectural authority remains with the approved design rather than individual implementation tasks.
- **Allocation:** Design governance, implementation task specifications and architectural review.
- **Verification:** Review implementation changes against their allocated design obligations, approved decisions and authorized task boundaries.
- **Traceability:** D00-06–D00-11, D01-03, D01-05–D01-08, SYS-QA-103–SYS-QA-106.

| Decision category | Agent authority |
|---|---|
| Local implementation detail within approved design | Permitted. |
| Architectural choice explicitly delegated by the design | Permitted within defined constraints. |
| Change to a requirement, public contract, protected design or approved architectural boundary | Requires applicable authorization before proceeding. |

Historical technology choices alone are not authorization to adopt them under the revised architecture. Apply the approved document authority, bounded autonomy and change control provisions.

#### SYS-CON-023 — Independent architectural conformance and verification integrity

- **Requirement:** Implementation conformity MUST be independently reviewed and supported by traceable verification evidence. Agents MUST NOT bypass required verification, weaken acceptance criteria, misrepresent test outcomes or self-authorize integration of their implementation.
- **Applicability:** All design changes, implementation tasks, pull requests and release acceptance.
- **Rationale:** Preserve assurance while allowing efficient, risk-based verification.
- **Allocation:** Architectural review, testing, CI and implementation governance.
- **Verification:** Inspect review independence, requirement coverage, test selection rationale, current evidence and applicable human authorization.
- **Traceability:** D00-07–D00-10, SYS-QA-106, SYS-QA-133–SYS-QA-140.

The approved targeted verification strategy remains in effect. This constraint does not require running the complete test suite for every change, but it prohibits omitting required verification merely to reduce execution time or agent token consumption. Independent review and human merge approval remain mandatory.

#### 3.12 Architectural enforcement strategy

Architectural constraints are first-class inputs to independent architectural review. A passing functional test suite alone does not establish architecture conformance. Automated verification and semantic review are complementary; not all architectural constraints can be satisfactorily verified by automated tests.

| Constraint category | Primary enforcement mechanism |
|---|---|
| Deployment and network boundaries | Deployment validation and integration tests |
| User isolation | Authorization, persistence and security tests |
| Information ownership | Architectural review and integration tests |
| Transactional integrity | Actual persistence and fault-injection tests |
| Provider boundaries | Dependency checks and provider contract tests |
| Component responsibilities and SRP | Architectural fitness checks and semantic review |
| V1 scope boundaries | Design and implementation review |
| Implementation governance | CI, protected artifacts and independent review |

For example, a fitness check can detect a prohibited import but cannot reliably establish that every class has a single coherent responsibility or reason for change. Retain independent semantic architectural review.

```mermaid
flowchart TD
    D["Approved SAD and SDD: requirements, constraints and component specifications"]
    D --> T["Bounded implementation task: allocated requirements and design references"]
    T --> I["Implementation agent"]
    I --> V["Automated verification: tests and fitness checks"]
    I --> A["Independent review: correctness and architectural conformance"]
    V --> H["Human approval: authorized integration"]
    A --> H
```

This is a conceptual authorization and assurance relationship, not a final agent orchestration workflow. The exact division of responsibilities among the PR review agent, architectural review agent and orchestration agent remains for Section 13 and subsequent implementation governance review. No separate agent infrastructure or particular orchestration framework is mandated here.

#### 3.12 Downstream decisions and closure

| Decision | Subsequent design boundary |
|---|---|
| Modular monolith versus other justified component organization | Section 5 |
| Detailed component dependencies | Section 5 |
| REST, SSE and interface conventions | Section 6 |
| PostgreSQL, physical schemas and transaction mechanisms | Sections 7 and 9 |
| Row-level security and security enforcement | Section 8 |
| Python, FastAPI, SQLAlchemy and Flyway selections | Section 9 |
| Ollama and Mem0 integration details | Section 9 |
| Container packaging and platform compatibility | Section 10 |
| Specific recovery procedures | Section 11 |
| Architectural fitness functions and review enforcement | Section 13 |
| Class structures, design patterns and coding conventions | Backend SDD |

These decisions are intentionally not established by Section 3.12. Preserve the approved V1 Mem0 direction and provider feasibility obligations. The constraints define what the architecture must protect rather than prescribing every realization mechanism.

All twenty-three constraints SYS-CON-001–SYS-CON-023 are owner-approved without additional considerations. Preserve all approved Sections 1–2 and 3.1–3.11 requirements, D01-25, and Phase 0/1 governance. No implementation or technology selection is authorized by these approvals. Proceed to Section 3.13 — Quality attribute prioritization and trade-offs, establishing how competing architectural drivers are reconciled without weakening mandatory constraints or previously approved requirements.

### 3.13 Quality attribute prioritization and trade-offs

**Status:** Approved (D01-26–D01-38; owner review 2026-12-27). The prioritization framework and trade-off policies establish architectural decision guidance for subsequent design and implementation. Numerical targets, technology selections, detailed realization, verification evidence and overall SAD approval remain pending.

#### Prioritization framework

Mimir has 150 active functional requirements, 174 quality attribute requirements and 23 mandatory architectural constraints. These policies govern the choice among conformant alternatives where architectural drivers compete. They are approved architectural decisions, not additional independently numbered functional or quality attribute requirements.

| Priority | Purpose | Architectural concerns |
|---|---|---|
| Mandatory conformance | Non-negotiable boundaries. | Security, user isolation, data integrity, durability, authorization, approved functional behavior and architectural constraints. |
| Core product value | Primary product optimization objectives. | Memory usefulness, contextual continuity, dependable assistance and inference independence. |
| Sustainable operation and engineering | Balance according to workload and evidence. | Responsiveness, resource efficiency, maintainability, extensibility, portability, operational simplicity, observability and development efficiency. |
| Future architectural evolution | Accommodate without premature implementation. | Agent harnesses, skill extensions, distributed deployment and cloud hosting. |

This framework is not a ranking of which approved requirements agents may ignore. Every applicable approved requirement remains binding according to its normative wording. The framework governs optimization decisions among conformant alternatives. Once a measurable performance or other acceptance threshold is approved, it is an acceptance obligation, not an optional optimization preference. Preserve the distinction between mandatory constraints, current requirements, optimization preferences, and pending characterization or feasibility decisions.

#### Reconciliation with original Mimir design

| Architectural concern | V1 disposition |
|---|---|
| Immediate conversation completion versus memory consistency | Durable asynchronous memory ingestion. |
| Rapid model execution versus persistent integrity | Preserve transactional acceptance and finalization. |
| Automatic recovery versus duplicate inference charges | Reconcile ambiguous outcomes; prohibit unsafe automatic replay. |
| Memory specificity versus cross-project usefulness | User-scoped memory with soft project relevance. |
| Persistence convenience versus privacy | Enforce owner isolation regardless of deployment size. |
| Extensibility versus implementation complexity | Explicit, independently replaceable provider boundaries. |
| Comprehensive verification versus engineering cost | Targeted verification with risk-based escalation and complete applicable release evidence. |
| Data deletion versus cross-store consistency | Permanent user-data deletion deferred under D01-25. |

D01-25 illustrates reduction of architectural complexity by explicit owner-approved revision of product scope, rather than independently weakening a data consistency obligation during implementation. Use applicable architectural change control when a significant trade-off cannot be reconciled within existing approved obligations. Preserve all approved Sections 1–2 and 3.1–3.12; these decisions do not waive constraints or reinstate superseded historical functionality.

#### D01-26 — Mandatory conformance before optimization

**Decision:** Mimir MUST satisfy all applicable approved requirements and architectural constraints. Optimization MUST occur within those boundaries.

If competing requirements cannot be reconciled, agents MUST escalate the conflict for an explicit architectural decision rather than independently relaxing either requirement. This governs all subsequent trade-off decisions.

| Proposed optimization | Disposition |
|---|---|
| Reduce database latency by bypassing authorization enforcement | Prohibited |
| Improve throughput by shortening transactions while preserving atomicity | Permitted |
| Reduce storage usage by deleting canonical history | Prohibited |
| Reduce storage usage through efficient persistent representations | Permitted |
| Improve responsiveness by moving eligible work into durable asynchronous processing | Permitted within approved behavioral and consistency boundaries |

**Traceability:** SYS-CON-001–SYS-CON-023, SYS-QA-106.

#### D01-27 — Memory-centric product value

**Competing concerns:** Memory usefulness versus implementation simplicity, computational efficiency and inference latency.

**Decision:** Among conformant architectural alternatives, Mimir SHOULD prioritize the usefulness and continuity of its managed-memory capabilities. Optimizations MUST NOT silently degrade approved memory behavior or undermine its user isolation, persistence or integrity.

The memory system is Mimir's distinguishing capability. Improving memory usefulness does not justify introducing an independent custom memory engine or implementing advanced retrieval techniques outside V1 scope.

| Preferred approach | Approach to avoid |
|---|---|
| Evaluate retrieval relevance using representative conversations. | Assume more retrieved memories always improve responses. |
| Tune compatible memory-generation and embedding models. | Automatically use the largest available models. |
| Assess memory quality before adopting efficiency optimizations. | Select memory configurations solely by computational cost. |
| Improve the existing provider integration. | Build a second competing memory engine. |

Evaluate memory quality and resource consumption together using the controlled behavioral evaluation framework approved in Section 3.9. Preserve the provider-managed lifecycle and approved context selection policies.

**Traceability:** D01-09, D01-17, SYS-FR-063–SYS-FR-081, SYS-QA-132, SYS-CON-009.

#### D01-28 — Transactional integrity and durability over execution speed

**Competing concerns:** Performance and responsiveness versus transactional consistency and persistence guarantees.

**Decision:** Mimir MUST preserve approved atomicity, durability and canonical information integrity. Performance improvements MUST NOT compromise these guarantees.

Prefer reducing the duration and cost of consistency-critical operations rather than weakening their consistency requirements. Avoid unnecessarily long persistence transactions spanning model inference; separate appropriately short consistency-critical transactions for durable acceptance and successful finalization from independent inference execution. Preserve Section 3.5 ACID/transaction-guarantee policy and the approved atomic boundaries (including the durable memory ingestion obligation where applicable).

```mermaid
flowchart LR
    subgraph A["Avoid: unnecessarily long transaction"]
        A1["Open transaction"] --> A2["Wait for model inference"] --> A3["Persist result and commit"]
    end
    subgraph B["Prefer: short consistency-critical transactions"]
        B1["Atomic acceptance"] --> B2["Execute inference independently"] --> B3["Atomic finalization"]
    end
```

This conceptual comparison does not define exact transactions, claim performance measurements, or impose distributed ACID across Mimir and its providers. Precise transaction realization remains for subsequent information architecture and backend SDD.

**Traceability:** SYS-QA-060–SYS-QA-063, SYS-QA-037, SYS-CON-014–SYS-CON-015.

#### D01-29 — Security and integrity over unrestricted availability

**Competing concerns:** Service availability versus security, authorization and data consistency.

**Decision:** Mimir MUST fail closed when required authorization, ownership or integrity guarantees cannot be established. Where safe, failures affecting one capability SHOULD NOT disable unrelated capabilities.

| Failure condition | Preferred response |
|---|---|
| Memory retrieval unavailable | Apply the approved explicit degraded-context policy. |
| Memory ownership cannot be established | Do not retrieve or disclose the affected information. |
| Remote inference provider unavailable | Report the failure; permit explicit user selection of an alternative. |
| Canonical persistence unavailable | Reject operations that cannot be durably or safely performed. |
| Authentication or authorization cannot be validated | Deny protected resource access. |
| Optional telemetry mechanism fails | Preserve independent authoritative operations where possible. |

The objective is maximum safe availability rather than maximum uptime at any cost. Follow approved dependency readiness, capability, isolation and failure policies.

**Traceability:** SYS-QA-041–SYS-QA-046, SYS-QA-072–SYS-QA-090, SYS-CON-005–SYS-CON-007.

#### D01-30 — Interactive responsiveness and asynchronous memory freshness

**Competing concerns:** Conversation responsiveness versus immediate incorporation of newly acquired memories.

**Decision:** Interactive conversation completion SHOULD remain independent of managed-memory processing. Mimir MUST preserve durable ingestion obligations, bounded background-work capacity and observable processing outcomes.

Conceptual timing: conversational inference precedes atomic successful finalization; the authoritative result is then available to the client. Where eligible, the same canonical finalization establishes the durable ingestion obligation. Subsequent background queueing and managed-memory processing occur independently of client completion and may finish later. This illustrates the existing asynchronous architecture, not actual latency measurements or new thresholds. SYS-CON-016 and the applicable MUST requirements remain authoritative; the optimization preference does not permit synchronous completion to depend on memory processing.

Prioritize conversational responsiveness over synchronous memory freshness. Do not allow background work to accumulate indefinitely or starve memory processing. Where necessary, admission policies protect the ability to process already accepted obligations. Preserve ordered per-owner memory processing and safe reconciliation.

**Traceability:** SYS-FR-067–SYS-FR-071, SYS-QA-018, SYS-QA-033, SYS-QA-050, SYS-CON-016.

#### D01-31 — Economical inference and context consumption

**Competing concerns:** Response quality and contextual completeness versus model latency, computational cost and token consumption.

**Decision:** Mimir SHOULD minimize unnecessary inference and embedding resource consumption while preserving applicable model capabilities, mandatory context and approved memory behavior.

Optimization SHOULD be based on representative measurements and behavioral evaluation rather than arbitrary context reduction.

| Optimization | Recommended direction |
|---|---|
| Context size | Include relevant information within approved context-budget policy. |
| Duplicate context | Avoid redundant history and memory material where safe. |
| Model configuration | Select appropriate models independently for each workload. |
| Embeddings | Avoid unnecessary recomputation while preserving configuration compatibility. |
| Provider usage | Respect user-selected provider authorization and billing arrangements. |

Illustrative candidate profile: subscription-backed or usage-based remote conversational generation; smaller compatible local memory-extraction model; compatible dedicated local embedding model. Not a required configuration for every user or approval of specific models. Preserve all approved local/remote, fully local, independent workload and deployment-profile obligations and feasibility qualifications.

Mimir MUST NOT automatically substitute a cheaper model, consume another user's entitlement, switch to billable inference or discard mandatory context as a resource optimization.

**Traceability:** SYS-FR-039–SYS-FR-043, SYS-FR-055–SYS-FR-059, SYS-QA-023–SYS-QA-024, SYS-QA-111, SYS-CON-004–SYS-CON-005.

#### D01-32 — Bounded capacity and operational simplicity

**Competing concerns:** Scalability and concurrency versus infrastructure complexity and resource efficiency.

**Decision:** Mimir V1 SHOULD prefer bounded, vertically scalable single-host operation over additional coordination infrastructure. Capacity pressure MUST be handled explicitly rather than through uncontrolled resource consumption.

Preferred progression when investigating a performance or scalability limitation:

1. Characterize the bottleneck.
2. Optimize the existing mechanism.
3. Tune bounded workload configuration.
4. Evaluate additional suitable hardware capacity.
5. Consider additional architectural infrastructure if justified.

For example, investigate connection ownership, pool configuration, transaction duration and workload admission before considering an external database connection pooler. Adding PgBouncer or PgCat should follow evidence of unresolved need and applicable approval, not be a default decision. The progression is not rigid when a known architectural defect or security issue requires direct correction. Preserve mandatory single-host scope and proportionate deployment infrastructure under SYS-CON-002, rather than treating scale preference as permission to introduce distributed coordination.

**Traceability:** D01-24, SYS-QA-026–SYS-QA-039, SYS-QA-172, SYS-CON-002, SYS-CON-018.

#### D01-33 — Maintainability and proportionate extensibility

**Competing concerns:** Future extensibility versus present implementation complexity.

**Decision:** Mimir MUST preserve approved architectural extension boundaries and the Single Responsibility Principle. Additional abstractions and design patterns SHOULD be introduced only where they address a demonstrated responsibility, substitution requirement, dependency boundary or meaningful testability need.

| Design opportunity | Preferred approach |
|---|---|
| Inference provider substitution | Explicit provider-neutral interface. |
| Managed-memory provider substitution | Independent managed-memory integration interface. |
| Context selection | Cohesive components with explicitly allocated policies. |
| Future agent harness | Preserve suitable existing boundaries without implementing the harness. |
| Simple internal computation | Use the simplest cohesive implementation consistent with coding standards. |

Identify both under-engineering (large poorly structured classes with unrelated responsibilities) and over-engineering (excessive interfaces, factories and abstraction layers that obscure otherwise straightforward behavior) in architectural review. Simplicity is a characteristic of good engineering, not a reason to relax explicit SRP or required provider boundaries.

**Traceability:** SYS-QA-091–SYS-QA-100, SYS-QA-107–SYS-QA-121, SYS-CON-008, SYS-CON-021.

#### D01-34 — Verified portability within supported scope

**Competing concerns:** Deployment portability versus implementation, testing and operational complexity.

**Decision:** Mimir SHOULD maximize portability within its explicitly approved and verified deployment matrix rather than attempt universal operating system, hardware or provider compatibility.

Preserve Linux and Apple Silicon evaluation targets under Section 3.11, isolate platform-specific integration details, prefer appropriate native hardware acceleration where supported, and preserve controlled migration between compatible environments. Do not implement additional platform-specific runtimes solely to increase theoretical portability or claim support for environments not adequately verified. If an intended platform proves infeasible, the decision to narrow V1 support MUST be explicitly reviewed rather than silently made by an implementation agent.

This does not finalize the platform matrix or assert compatibility or performance results. Section 10.1 retains the supported environment decisions.

**Traceability:** SYS-QA-158–SYS-QA-174, SYS-CON-002, SYS-CON-004, SYS-CON-019.

#### D01-35 — Proportionate observability

**Competing concerns:** Diagnostic detail versus confidentiality, storage consumption and operational overhead.

**Decision:** Mimir MUST provide sufficient observability to support approved operational inspection, troubleshooting, recovery and verification. Diagnostic collection SHOULD be proportionate to those purposes and MUST preserve applicable privacy and retention boundaries.

| Information | Recommended treatment |
|---|---|
| Execution state and unresolved obligations | Preserve authoritative evidence. |
| Model and provider provenance | Record applicable non-sensitive information. |
| Performance and resource measurements | Collect meaningful bounded metrics. |
| Complete prompts and memory contents | Do not retain additional diagnostic copies by default; preserve approved sensitive-content restrictions. |
| Detailed execution traces | Collect only appropriate, bounded diagnostic information. |
| External telemetry | No external export by default; retain the approved local-only and privacy obligations. |

Make the system understandable and diagnosable without requiring a major additional data platform. Preserve Section 3.10 exclusions, authoritative/diagnostic information separation, bounded retention and observability failure containment.

**Traceability:** SYS-QA-141–SYS-QA-157, SYS-CON-007, SYS-CON-018.

#### Engineering efficiency versus runtime efficiency

Distinguish runtime resource and token consumption from the cost of building and maintaining the system.

| Runtime efficiency | Engineering efficiency |
|---|---|
| Tokens consumed by Mimir's inference providers | Tokens consumed by coding and review agents |
| Embedding and model execution cost | Test execution and CI cost |
| Conversation response latency | Implementation and review cycle time |
| Memory-processing throughput | Rework and repeated verification |

Original Mimir implementation experience identified lengthy verification and considerable agent token usage. The approved engineering efficiency policy addresses this concern independently of application model-workload optimization.

#### D01-36 — Engineering efficiency without reduced assurance

**Competing concerns:** Development-agent token consumption and implementation cycle time versus software correctness and architectural assurance.

**Decision:** Mimir SHOULD minimize unnecessary engineering verification, context consumption and rework. Efficiency improvements MUST NOT bypass mandatory verification, independent review or applicable acceptance obligations.

Preferred optimization areas:

1. **Task and context precision:** Supply a narrowly defined objective, applicable requirement/constraint identifiers, authoritative component specifications, permitted implementation boundaries, required verification and explicit escalation conditions. Avoid indiscriminate retrieval of the entire repository and SAD/SDD for every task; expand context when risk or uncertainty requires it.
2. **Prevent implementation rework:** Improve precision of component specifications and acceptance scenarios before implementation. Evaluate test-first and red/green TDD workflows in subsequent engineering governance work as possible means of establishing expected behavior before implementation, reducing repeated correction cycles and improving automated verification. Do not mandate a particular TDD or agent orchestration workflow in the SAD.
3. **Selective verification:** Preserve Section 3.9's deterministic impact/risk-based test selection, mandatory baseline and escalation. Run relevant tests even if expensive; expand scope where impact or risk is uncertain.
4. **Reduce unnecessary review activity:** Independent reviewers inspect actual changes, design conformance, requirement coverage and current evidence. Do not indiscriminately rerun every successful verification check, retrieve unrelated documents/files, consume complete successful test logs repeatedly or repeat resolved reviews without relevant change. Reuse current applicable evidence under SYS-QA-138, with independent assessment and escalation where evidence is stale, incomplete or unreliable.

| Verification tier | Applicable scope |
|---|---|
| Targeted | Affected component and applicable mandatory checks. |
| Expanded | Affected integrations and cross-cutting invariants. |
| Milestone | Applicable cumulative integration and regression checks. |
| Release | Complete applicable acceptance and release evidence. |

Scope expands with architectural impact and risk; no prescribed test-suite percentages, authorization to omit required checks or change to current CI gates. Preserve independent review, human merge authorization, protected-artifact governance and task stop boundaries. Detailed engineering workflow design remains in Section 13 and later implementation governance.

**Traceability:** SYS-QA-104, SYS-QA-134–SYS-QA-140, SYS-CON-022–SYS-CON-023.

#### D01-37 — Evidence-based performance and efficiency targets

**Competing concerns:** Early acceptance-target definition versus realistic characterization of the supported environment.

**Decision:** Numerical performance, resource, capacity, recovery, AI behavioral quality and engineering efficiency targets MUST be established through reproducible characterization and explicit approval where required by the accepted design.

Retain the Section 3.1 two-stage benchmarking strategy:

| Stage | Purpose |
|---|---|
| Stage A | Define measurable requirements, representative scenarios and investigation objectives. |
| Stage B | Characterize the reference environment and establish justified numerical acceptance thresholds. |

For engineering efficiency, characterize the following applicable measurements under SYS-QA-140:

| Measurement | Purpose |
|---|---|
| Test execution wall-clock time | Identify verification bottlenecks. |
| Aggregate CI compute consumption | Identify unnecessarily expensive execution. |
| Agent input and output tokens, where measurable | Identify context and reasoning overhead. |
| Implementation-to-approval duration | Characterize overall task efficiency. |
| Review and correction cycles | Identify implementation rework. |
| Defects and architectural violations detected | Evaluate assurance effectiveness. |

Do not optimize any one measurement in isolation. For example, a hypothetical reduction in test execution time would not constitute an improvement if it resulted in more implementation defects and substantially more expensive review cycles. Preserve the approved benchmark invocation, test-selection, real-provider control and evidence policies. No new numerical targets or mandatory benchmarking schedules are established here.

**Traceability:** SYS-QA-001–SYS-QA-013, SYS-QA-026, SYS-QA-132, SYS-QA-137, SYS-QA-140, SYS-QA-174.

#### D01-38 — Explicit architectural trade-off governance

**Decision:** Significant trade-offs MUST be assessed and documented against the approved requirements, constraints and architectural drivers. Agents MUST escalate trade-offs that require modifying approved obligations or exceed their delegated authority.

```mermaid
flowchart TD
    C["Identify competing architectural concerns"] --> A["Identify viable alternatives; assess requirements, constraints and evidence"]
    A --> Q{"Feasible alternative satisfies all applicable approved obligations?"}
    Q -->|Yes| P["Compare conformant alternatives using approved priorities"]
    P --> D["Select within delegated authority or obtain required approval"]
    Q -->|No or uncertain| L["Document conflict, feasibility limitation and consequences"]
    L --> E["Escalate for an explicit architectural decision"]
```

For architecturally significant trade-offs, include the following in the existing architectural decision record convention rather than establishing a competing specification or requiring a new record for each local implementation detail:

| Field | Required information |
|---|---|
| Decision context | The architectural problem or competing concerns. |
| Affected specifications | Applicable requirement and constraint identifiers. |
| Alternatives | Viable approaches considered. |
| Benefit and cost | Quality attributes improved or adversely affected. |
| Evidence | Measurements, verification or documented feasibility findings. |
| Selected approach | Decision and rationale. |
| Residual risk | Known limitations and outstanding concerns. |
| Authority | Delegated decision or required owner approval. |
| Reconsideration conditions | Circumstances that warrant revisiting the decision. |

Apply Section 0 and Phase 0 change control. An ADR authorizes and explains a significant decision, not a competing specification; reflect approved changes in canonical affected design artifacts. No significant constraint or acceptance obligation can be waived by recording a trade-off without applicable approval.

**Traceability:** D00-07, D01-03, D01-05, SYS-QA-103–SYS-QA-106, SYS-CON-022.

#### Consolidated trade-off policy

The matrix provides a concise reference for subsequent design and implementation agents; it does not replace the canonical decisions or the underlying requirement qualifications.

| Competing concerns | Preferred disposition |
|---|---|
| Performance vs. transactional integrity | Preserve integrity; optimize transaction boundaries. |
| Availability vs. security | Fail closed where necessary; contain independent capability failures. |
| Responsiveness vs. immediate memory freshness | Durable asynchronous memory processing. |
| Memory usefulness vs. model-token efficiency | Optimize against measured quality, context integrity and resource consumption. |
| Concurrency vs. resource consumption | Bounded independent workload execution. |
| Scalability vs. operational simplicity | Prefer single-host vertical scaling and measured optimization. |
| Extensibility vs. complexity | Maintain justified substitution boundaries without speculative abstractions. |
| Portability vs. engineering effort | Verify explicitly supported environments. |
| Observability vs. privacy and overhead | Collect sufficient, bounded, privacy-preserving diagnostics. |
| Engineering efficiency vs. assurance | Apply targeted verification, progressive context and independent review. |
| Conflicting mandatory requirements | Escalate for an explicit architectural decision. |

#### 3.13 closure and Section 3 baseline

All thirteen decisions D01-26–D01-38 are owner-approved without additional considerations. This completes the Section 3 architectural drivers, quality attribute and constraint specification at the approved requirements/policy level. Preserve 150 active functional requirements, the five deferred functional requirement identifiers under D01-25, 174 approved quality attribute requirements and 23 approved mandatory system constraints. The thirteen prioritization decisions are not additional SYS-FR, SYS-QA or SYS-CON entries.

Carry forward Stage B reference environment and benchmark characterization, resource and capacity limits, recovery characterization, measured and approved acceptance thresholds, AI behavioral evaluation, engineering efficiency characterization, provider/platform feasibility, detailed responsibility allocation and architectural realization, conformance verification and traceability into subsequent architecture and backend SDD design. The approved trade-off policies do not authorize technology selection, implementation work, CI changes, or release acceptance. Overall SAD approval remains pending Sections 4–13 and the comprehensive owner review.

Proceed to Section 4 — System Context and Boundaries, beginning with Section 4.1 — System context diagram. Use the approved product scope, functional requirements, quality attributes, constraints and trade-off policies to identify actors, external systems, system and dependency boundaries and environmental assumptions, with textual boundary statements accompanying the context diagram. Keep system context distinct from internal decomposition and technology realization; reserve those decisions for their allocated subsequent sections.

## 4. System Context and Boundaries

**Status:** Approved in full at the system-context, actor, dependency, ownership, assurance and environmental-assumption level (Sections 4.1–4.6; D01-39–D01-89, completed 2026-12-27). Detailed system realization and acceptance evidence remain downstream.

*Section responsibility (authoring guidance, not normative design):* Define Mimir in relation to users, external systems and its operating environment.

### 4.1 System context diagram

**Status:** Approved (D01-39–D01-44; owner review 2026-12-27). The logical system context and supporting boundary viewpoint are approved. Detailed actor definitions, external system inventory, system ownership, dependency responsibilities and environmental assumptions remain for Sections 4.2–4.6. Internal decomposition, communication contracts, security mechanisms, technology selections and physical deployment topology remain downstream.

#### Context modeling scope and reconciliation

Use a C4-inspired Level 1 context viewpoint, supplemented by a view of the supporting infrastructure and its boundaries. Establish the relationship between Mimir, its human actors, compatible clients and external dependencies before defining internal subsystems or software components.

Reconcile the original backend architecture (particularly its mission, invariants, domain ownership and deployment/operations sections) with the approved Sections 1–3:

| Architectural concern | Revised context |
|---|---|
| Mimir backend | Canonical owner of application behavior and conversation history. |
| CLI/TUI and web interfaces | Independently designed clients using the canonical backend interface. |
| Managed memory | Independently replaceable provider, initially Mem0 subject to feasibility. |
| Local inference | First-class capability, initially evaluating Ollama. |
| Remote inference | First-class capability through individually authorized provider connections. |
| Canonical persistence | Separate from provider-managed memory persistence. |
| Deployment | Single-host, self-hosted and loopback-only client-facing inbound access. |
| Administration | Restricted operational and account-management responsibilities. |
| Future agentic capabilities | Outside the V1 scope. |

The placement of Mimir is independent of the placement of its inference workloads. Mimir remains locally hosted and retains authoritative application information even when an explicitly selected remote provider performs model inference. Preserve D01-25 and all approved capability, data lifecycle, ownership and trust boundaries.

#### Architectural viewpoints and boundary notation

| Boundary | Defines |
|---|---|
| System ownership boundary | Software and application behavior owned by Mimir. |
| Deployment boundary | Software, runtimes and infrastructure operating on the same host. |
| Trust boundary | Where authentication, authorization, isolation and information protection must be enforced. |

These boundaries are related, not interchangeable. Locally hosted third-party dependencies need not be Mimir-owned software. A local connection does not establish authorization. Trust boundaries require separate explicit treatment in Section 8; the context diagrams are not a complete threat model.

#### Logical system context

```mermaid
flowchart TD
    U1["Personal user A"]
    U2["Personal user B"]
    AD["Deployment administrator"]
    C["Compatible local client"]

    U1 --> C
    U2 --> C

    C -->|"Authenticated interaction"| M["Mimir backend"]
    AD -->|"Restricted administration"| M

    M -->|"Canonical persistence"| DB["Relational persistence"]
    M -->|"Managed-memory operations"| MM["Managed-memory provider"]
    M -->|"Local model workloads"| LI["Local inference runtime"]
    M -->|"Authorized remote model workloads"| RI["Remote inference provider"]

    U1 -.->|"Own provider entitlement"| RI
    U2 -.->|"Own provider entitlement"| RI

    classDef core fill:#dbeafe,stroke:#2563eb,color:#172554
    class M core
```

The Mimir backend is represented as a black box with respect to internal decomposition. Multiple personal users may interact with the same deployment without sharing personal information, managed memories or remote provider credentials. The same personal user may use local inference for one conversation and remote inference for another. User A and B illustrate distinct owners, not a required account count or separate user types. Individual provider-entitlement relationships do not imply shared external accounts, a distinct provider entitlement service or a prescribed authorization flow.

#### Supporting viewpoint: deployment and software ownership

```mermaid
flowchart TD
    U["Authenticated personal users"]
    A["Deployment administrator"]

    subgraph HOST["Single self-hosted deployment environment"]
        C["Compatible local clients"]

        subgraph OWNED["Mimir-owned backend software"]
            B["Canonical Mimir backend"]
        end

        subgraph DEP["Local supporting dependencies"]
            DB["Canonical persistence infrastructure"]
            MM["Managed-memory provider"]
            VS["Provider-managed memory storage"]
            LI["Local inference runtime"]
        end

        C <-->|"Loopback interface"| B
        B -->|"Canonical data operations"| DB
        B -->|"Memory ingestion, retrieval and browsing"| MM
        MM -->|"Provider-owned storage and indexing"| VS
        B -->|"Local model workloads"| LI
        MM -.->|"Applicable model workloads"| LI
    end

    subgraph REMOTE["External provider environment"]
        RI["Remote inference service"]
        PA["Provider authorization and entitlement"]
    end

    U --> C
    A -->|"Authorized local administration"| B
    A -->|"Infrastructure management"| DEP
    B -->|"Selected remote inference"| RI
    B -.->|"Provider connection management"| PA
    MM -.->|"Conditional authorized memory workloads"| RI
    PA -.->|"Provider access"| RI

    classDef core fill:#dbeafe,stroke:#2563eb,color:#172554
    class B core
```

Arrows represent logical interactions, not specific network connections, SDK calls, process boundaries, implementation sequences or additional approved access paths. In particular, the conditional managed-memory model-workload relationships do not prescribe direct Mem0 inference calls versus Mimir-controlled integration mechanisms. That realization requires design and feasibility assessment. All remote model workloads remain governed by the owner-scoped selected connection, authorization and data-transfer policies of Section 2.3, including no automatic provider or billing fallback. Infrastructure administration is restricted to allocated operational responsibilities, not ordinary access to personal content or provider entitlements. The provider-managed memory storage node is a logical responsibility, not a requirement to deploy a separate process or an additional Mimir-owned memory store.

| Context element | Initial technology direction |
|---|---|
| Canonical persistence infrastructure | PostgreSQL candidate. |
| Managed-memory provider | Mem0, selected initial provider subject to feasibility. |
| Provider-managed memory storage | Qdrant candidate, subject to provider compatibility. |
| Local inference runtime | Ollama candidate. |
| Remote inference service | OpenAI, Anthropic or other supported provider candidates. |
| Compatible local clients | API verification clients initially; independently developed CLI/TUI subsequently. |

Except for the approved initial Mem0 direction, named technologies remain candidates for formal assessment in Section 9; no compatibility claim or new selection follows from diagram labeling. Preserve the preferred subscription-backed remote inference route subject to officially authorized feasibility and the required usage-based remote path. Future web engineering remains deferred.

#### Authoritative textual boundary interpretation

**Mimir-owned backend.** Mimir owns authoritative application behavior, including user identity and authorization, projects and canonical conversation history, working-context assembly, model selection and execution coordination, managed-memory ingestion coordination and retrieval integration, durable execution/recovery state, and administrative and operational interfaces. Mimir does not own implementation of the external model runtimes or managed-memory framework.

**Locally hosted external dependencies.** External dependencies can be physically local without being Mimir-owned software. The self-hosted deployment encompasses Mimir's backend application and provider integration mechanisms alongside necessary third-party dependencies (relational persistence, managed-memory provider, provider-managed storage and local model runtime). Mem0 integration may be an in-process library or a separately hosted local service, subject to technology and integration decisions; neither changes the logical ownership boundary. Do not equate a logical dependency with a process or container. Preserve private infrastructure access and loopback-only client-facing ingress.

**Information authority.** Preserve the distinction between authoritative application information, provider-managed memory and provider-specific model execution.

| Information | Authority |
|---|---|
| Mimir users and sessions | Mimir |
| Projects and conversation history | Mimir |
| Execution acceptance and outcomes | Mimir |
| Working-context assembly | Mimir |
| Managed-memory records, consolidation and indexing | Managed-memory provider |
| External provider identity and entitlements | Applicable remote provider |
| Model generation | Selected inference runtime or service |

An external inference service performing model generation does not become the authoritative owner of Mimir's conversation history, canonical execution outcome or managed-memory lifecycle. The relational persistence mechanism stores Mimir-owned canonical state; the memory provider owns managed-memory persistence and mutation. Detailed information ownership and physical representation remain for Sections 4.4–4.5 and 7.

#### Representative operating profiles

| Profile | Model-workload placement | Required boundary |
|---|---|---|
| Fully local | Local conversational and standalone model execution, memory generation and embeddings on suitable provisioned hardware. | No required internet connectivity or remote provider credentials after provisioning; authoritative persistence remains self-hosted. |
| Hybrid | Selected owner-authorized remote inference with locally hosted memory infrastructure and independently configured memory generation and embedding workloads. | Authoritative application and managed-memory persistence remain self-hosted; transmit only approved applicable owner-scoped input. |

The hybrid profile is illustrative, not the exclusive supported configuration. Remote memory-generation workloads remain possible subject to explicit configuration, individual authorization and compatibility verification. Preserve approved Sections 2.3, 2.5, 3.11 and SYS-CON-004–SYS-CON-005. No local/remote preference in system capability, independent workload behavior, specific model choice or actual performance claim is implied.

#### D01-39 — System context viewpoint

**Decision:** The SAD MUST establish the system context through a high-level diagram and accompanying authoritative textual boundary statements. Supporting viewpoints MAY elaborate software ownership, deployment placement and external dependencies.

The system context diagram MUST NOT be treated as a detailed component diagram, deployment specification or communication sequence.

**Rationale:** Provide a consistent architectural reference that agents can interpret without inventing implementation details from diagram notation.

**Traceability:** D01-03, D01-07, D00-09.

#### D01-40 — Mimir software ownership and client boundaries

**Decision:** The canonical Mimir backend is the primary system under design for the current development effort. Compatible client applications interact through the canonical backend interface and maintain separate design and implementation boundaries.

The CLI/TUI and future web interface remain part of the intended Mimir product family but are not prerequisites for backend implementation or acceptance.

**Rationale:** Preserve independent backend development while maintaining coherent system-wide architecture.

**Traceability:** D01-01, D01-19, SYS-CON-020.

#### D01-41 — Human interaction boundaries

**Decision:** The system context MUST distinguish authenticated personal-user interactions from authorized deployment administration. Each user's application identity, information and remote provider authorization MUST remain independent of other users.

Local-only and remote-inference users represent usage profiles rather than necessarily distinct account types.

**Rationale:** Preserve multi-user isolation and separation of administrative responsibilities from personal assistance.

**Traceability:** D01-11, D01-13, SYS-FR-001–SYS-FR-013, SYS-CON-006.

#### D01-42 — Local deployment and external dependency boundaries

**Decision:** The architecture MUST distinguish the Mimir-owned software boundary from the single-host deployment boundary. Locally hosted third-party dependencies remain logically external to the Mimir-owned application, independently of whether they are integrated as libraries, processes or containers.

Client-facing inbound access remains restricted to loopback.

**Rationale:** Preserve software composability, independent dependency replacement and minimal deployment complexity.

**Traceability:** D01-22–D01-24, SYS-CON-002–SYS-CON-003, SYS-CON-008.

#### D01-43 — Local and remote inference context

**Decision:** The system context MUST represent local inference and explicitly authorized remote inference as independent, first-class execution paths.

External provider interactions MUST preserve the owning user's authorization, selected provider connection and applicable data boundaries. Fully local operation MUST remain independent of required remote provider interactions after provisioning.

**Rationale:** Preserve inference independence, data sovereignty and individual ownership of provider subscriptions and usage.

This decision does not prescribe how provider authorization or model calls are technically implemented.

**Traceability:** D01-10, D01-12–D01-14, SYS-FR-030–SYS-FR-043, SYS-CON-004–SYS-CON-005.

#### D01-44 — Authoritative dependency responsibilities

**Decision:** The system context MUST distinguish Mimir's canonical application and execution information from provider-managed memory information and external inference execution.

Access to external dependencies MUST occur through their designated architectural integration boundaries. Clients MUST NOT bypass the canonical backend to interact directly with the underlying persistence, managed-memory or inference infrastructure for Mimir application operations.

**Rationale:** Prevent competing sources of truth, preserve provider encapsulation and enforce consistent application behavior.

Exact component relationships and permitted dependencies will be specified in Sections 5 and 6.

**Traceability:** D01-17, D01-19, D01-23, SYS-CON-008–SYS-CON-009, SYS-CON-020–SYS-CON-021.

#### 4.1 downstream decisions and closure

| Concern | Design section |
|---|---|
| Detailed actor responsibilities | 4.2 |
| External system inventory | 4.3 |
| Formal system ownership boundary | 4.4 |
| Detailed external dependency responsibilities | 4.5 |
| Operating environment assumptions | 4.6 |
| Internal backend decomposition | 5 |
| Communication protocols and interfaces | 6 |
| Information ownership and persistence design | 7 |
| Authentication and trust-boundary enforcement | 8 |
| Technology selections | 9 |
| Process, container and deployment topology | 10 |

All six decisions D01-39–D01-44 are owner-approved without additional considerations. The context viewpoints and textual boundary interpretations establish system-level relationships, not detailed component specifications, technology selections or implementation authorization. Preserve approved Sections 1–3 and pending feasibility, characterization and conformance decisions.

Proceed to Section 4.2 — Human actors, deriving actor relationships, responsibilities and authority boundaries from the approved context and identity, administration and security requirements. Do not invent new account roles or permission mechanisms without applicable approval.

### 4.2 Human actors

**Status:** Approved (D01-45–D01-51; owner review 2026-12-27). Human actor responsibilities, authority and trust relationships are approved at the system-context level. Authentication, permissions, administrative mechanisms, interfaces and physical realization remain downstream.

#### Reconciliation with the original design

Preserve the original private, administrator-provisioned, multi-user model, while refining actor and identity boundaries to accommodate independent local and remote inference.

| Original design | Revised V1 disposition |
|---|---|
| Administrator-provisioned accounts | Retained. |
| Public account registration disabled | Retained. |
| Independent user authentication | Retained. |
| Private conversations and managed memories | Retained. |
| Administrative account deletion | Deferred under D01-25. |
| Local infrastructure administration | Retained. |
| External provider identities | Expanded to support individually authorized remote provider connections. |
| Shared local inference resources | Retained, subject to deployment resource policies. |
| Family members accessing Mimir remotely | Deferred beyond V1. |

Avoid introducing an elaborate enterprise identity/authorization framework merely to distinguish ordinary users and operators. Define explicit system-level authority boundaries; detailed security enforcement and technology selection are downstream. Preserve Sections 1–3 and 4.1.

#### Human actor model

```mermaid
flowchart TD
    U["Personal user: owns and uses personal information and assistant capabilities"]
    A["Deployment administrator: operates and maintains the deployment"]
    U --> M["Mimir backend: enforces applicable authority"]
    A --> M
```

Two primary human runtime actors represent different responsibilities, not necessarily different people. An individual may be both deployment administrator and personal user; their own ordinary conversation interactions remain subject to the same personal-resource authorization model as other users.

| Actor or contextual role | Classification | V1 status |
|---|---|---|
| Personal user | Primary runtime actor | Required |
| Deployment administrator | Primary runtime actor | Required |
| Host operator | Operating-environment role | Required trust assumption |
| Remote provider account holder | Personal-user contextual role | Supported |
| Local-only user | Personal-user usage profile | Supported |
| Future remotely connected family member | Future deployment scenario | Deferred |
| Design owner | Engineering governance role | Outside runtime architecture |

These classifications do not establish separate Mimir account types or permission groups for each row.

#### Personal user

**Purpose:** An individually identified person who uses Mimir as their personal AI assistant and owns the application information associated with their account.

| Functional domain | Personal-user authority |
|---|---|
| Account | Authenticate, inspect and modify supported personal preferences, change password and revoke sessions. |
| Projects | Create, inspect and manage owned projects, including deletion of empty projects. |
| Conversations | Create, continue, branch, archive, restore and inspect owned conversations. |
| Inference | Select authorized models, initiate inference, observe execution and request cancellation. |
| Managed memory | Benefit from automatic memory processing and browse owned managed-memory records. |
| Provider connections | Configure, authorize, inspect, disable and remove individually owned remote provider connections. |
| Data retrieval | Retrieve owned canonical history and browse applicable owned memories. |
| Diagnostics | Inspect applicable status, errors and provenance associated with their own operations. |

Preserve applicable requirements and access restrictions throughout. Personal users must not acquire authority to access another user's protected resources or credentials; perform deployment-wide administration; change global security or resource policies; directly mutate provider-managed memories; permanently delete canonical conversation history, managed memories or persistent user accounts in V1; or bypass Mimir's canonical interfaces to access underlying infrastructure for application operations. Application-resource ownership does not imply unrestricted access to storage or provider mechanisms.

| Personal-user usage profile | Identity and model access |
|---|---|
| Local-only user | Mimir account credentials; locally hosted models; no required external provider account; access to canonical conversation and managed-memory capabilities on a suitable supported deployment. |
| Remote-inference user | Same Mimir identity model; independently authorized remote connection; own subscription or API billing; unchanged canonical conversation and memory ownership. |

A person may alternate between supported usage profiles without another Mimir account or migration of personal information. Respect applicable model capabilities, deployment policies and explicit provider selection; no automatic provider or billable fallback.

#### Deployment administrator

**Purpose:** An explicitly authorized operator responsible for establishing and maintaining a safe, functioning Mimir deployment. This actor has operational responsibilities rather than ownership of every user's personal information.

| Responsibility | Authorized operational scope |
|---|---|
| Installation | Install and validate a supported deployment. |
| Configuration | Configure infrastructure, enabled provider capabilities and deployment secrets. |
| Account provisioning | Establish initial and additional private Mimir accounts. |
| Account lifecycle | Disable and reactivate accounts. |
| Password recovery | Perform authorized administrative password reset. |
| Local model management | Provision and configure supported local model resources. |
| Workload management | Establish deployment-wide resource and concurrency policies. |
| Service lifecycle | Perform controlled startup, shutdown and restart. |
| Operational inspection | Inspect health, dependency availability and applicable operational diagnostics. |
| Maintenance | Perform approved cleanup and controlled reconciliation. |
| Recovery | Initiate coordinated backup, restoration and supported migration. |
| Upgrades | Apply authorized software and persistence upgrades. |

These responsibilities allocate the already approved Section 2.9 requirements; they do not authorize additional administrative functionality.

**Administrative limitations:** Deployment administrators must not automatically receive application-level authority to browse every user's private conversation or managed-memory contents; retrieve another user's provider credentials; invoke inference using another user's subscription; impersonate a personal user through an administrative application feature; directly rewrite committed conversation history; perform permanent account or managed-memory purges in V1; or blindly replay uncertain executions or memory-processing operations. Authorized maintenance and recovery responsibilities remain subject to approved information protection, integrity, retention and reconciliation policies. Do not conflate trusted host privileges with ordinary administrative application permissions.

| Deployment administrator controls | Personal user controls |
|---|---|
| Enabled provider integrations | Selection among authorized providers |
| Deployment-wide local-only restrictions | Personal inference preferences |
| Available local models | Selection among available models |
| Resource and concurrency limits | Requests within those limits |
| Supported workload policies | Permitted individual workload preferences |
| Deployment secrets | Individually owned provider authorization |

Deployment-wide restrictions take precedence over conflicting personal preferences (SYS-FR-145). E.g., an enabled local-only deployment policy cannot be bypassed by a configured remote connection; permitting a remote provider at deployment level does not authorize using a user's credentials. Preserve owner-scoped remote authorization and applicable independent workload configuration.

#### Host operator versus application administrator

```mermaid
flowchart TD
    subgraph HOST["Host operating environment: trusted operator with applicable OS and infrastructure privileges"]
        subgraph APP["Mimir application security boundary"]
            U["Personal-user authority: owner-scoped resources"]
            A["Administrative authority: restricted operational capabilities"]
        end
    end
```

Application authorization and operating-system privileges are distinct trust concerns. A person with unrestricted administrative access to the host may technically be capable of inspecting files, databases, process memory or deployment secrets. Mimir V1 does not claim comprehensive protection against a malicious or compromised privileged host operator. This trust assumption must not justify unnecessary privileges in the application.

| Principle | Architectural implication |
|---|---|
| Trusted host operation | Rely on appropriate host security and authorized infrastructure management. |
| Restricted application administration | Limit administrative capabilities to explicitly allocated responsibilities. |
| Private user information | Ordinary application operations remain subject to user ownership and authorization. |
| Protected recovery | Backups and restoration preserve confidentiality and access boundaries. |

No decision here mandates a privileged local command, administrative application interface or separate administrative authentication mechanism. Define the mechanisms in Sections 8, 10 and 11.

#### Identity and entitlement boundaries

A human individual may possess multiple independently authorized identities. Their contexts must not be assumed interchangeable.

| Identity context | Authority |
|---|---|
| Mimir account | Owned projects, conversations, memories and authorized application operations. |
| Host operating-system identity | Host and infrastructure access according to operating-system privileges. |
| External provider identity | Authorized remote model capabilities and applicable subscription or billing entitlements. |

Illustrative initial multi-user installation:

| Concern | Personal user A (also authorized deployment administrator) | Personal user B (family member) |
|---|---|---|
| Mimir account | Independent | Independent |
| Conversations | User A's own | User B's own |
| Managed memory | User A's own | User B's own |
| Local inference runtime | Shared deployment resource | Shared deployment resource |
| Remote provider authorization | User A's own subscription or other authorized connection | User B's independently authorized connection, if desired |
| Deployment administration | Explicitly authorized | Not implied by ordinary user status |

Either user may use the local model runtime without a remote provider account. Remote inference requires the applicable user's own authorization. This scenario remains subject to the loopback-only V1 boundary; it does not authorize LAN access from separate devices.

#### Account lifecycle and actor relationships

```mermaid
stateDiagram-v2
    [*] --> Active: Authorized provisioning
    Active --> Disabled: Administrator disables
    Disabled --> Active: Administrator reactivates
    note right of Disabled
        Persistent information retained
        Authenticated access revoked
        Execution controls applied
    end note
```

Conceptual lifecycle, not a final state-machine or persistence specification. Administrative password recovery does not disclose an existing password or automatically establish a valid session; the affected user must authenticate under approved credential/session policies. Account reactivation does not restore previously revoked sessions or automatically regenerate interrupted inference work. Preserve D01-25 and SYS-FR-003–SYS-FR-011, SYS-FR-101 and SYS-FR-146, including durable obligations and safe reconciliation of held work. No permanent account purge.

#### D01-45 — Human actor classification

**Decision:** Mimir V1 MUST distinguish personal users and deployment administrators as its primary human runtime actors. Local-only use, remote inference and external provider account ownership represent contextual usage profiles rather than additional mandatory Mimir account types.

**Rationale:** Establish a clear actor model without introducing unnecessary identity-management complexity.

**Traceability:** D01-11, D01-13, D01-41.

#### D01-46 — Personal-user resource authority

**Decision:** Personal users MUST exercise authority only over their own resources and explicitly authorized application operations. Personal-resource ownership MUST NOT imply deployment-administration authority or direct unrestricted access to underlying infrastructure.

**Rationale:** Preserve consistent owner isolation independently of client behavior and deployment size.

**Traceability:** SYS-FR-001, SYS-QA-076, SYS-CON-006, SYS-CON-020.

#### D01-47 — Restricted deployment-administrator authority

**Decision:** Deployment administrators MUST have explicitly authorized access to the operational capabilities required to provision, configure, maintain and recover Mimir. Administrative authority MUST NOT automatically confer unrestricted application-level access to private user information or provider credentials.

**Rationale:** Support practical self-hosting without compromising application-level privacy.

**Traceability:** SYS-FR-138–SYS-FR-155, SYS-QA-087.

#### D01-48 — Separation of administrative and host trust contexts

**Decision:** The architecture MUST distinguish restricted application-administration authority from privileged access to the underlying host. A human individual MAY perform both personal-user and administrative responsibilities, but each interaction MUST be governed by its applicable authorization boundary.

Mimir V1 does not claim comprehensive protection against a compromised or malicious privileged host operator.

**Rationale:** Establish a realistic self-hosted security model without treating host trust as unrestricted application authority.

**Traceability:** SYS-FR-147, SYS-QA-072, SYS-QA-087, SYS-CON-006–SYS-CON-007.

#### D01-49 — Independent provider identity and entitlement ownership

**Decision:** External provider identities, credentials and entitlements MUST remain distinct from Mimir and host identities. Remote provider authorization MUST belong to the applicable personal user and MUST NOT establish Mimir authentication or administrative authority.

Deployment-wide provider configuration MUST NOT authorize the use of another user's remote connection.

**Rationale:** Preserve independent user billing, inference choice and fully local operation.

**Traceability:** D01-13, SYS-FR-004, SYS-FR-013, SYS-FR-036–SYS-FR-043, SYS-CON-005.

#### D01-50 — Private account provisioning and lifecycle authority

**Decision:** Mimir V1 MUST use authorized administrative account provisioning and restricted account lifecycle management. Public self-registration MUST NOT be supported. Administrative account disablement, reactivation and password recovery MUST preserve the approved non-destructive lifecycle and session and execution-control obligations.

**Rationale:** Support a private multi-user installation without public identity-management or destructive account-purge infrastructure.

**Traceability:** D01-25, SYS-FR-003, SYS-FR-010–SYS-FR-011, SYS-FR-101, SYS-FR-146.

#### D01-51 — Deferred and non-runtime actor boundaries

**Decision:** Future remotely connected users and future agentic capabilities MUST NOT expand the V1 actor or access model. Design owners, implementation agents, orchestration agents and architectural review agents belong to engineering governance, not the operational human actor model of Mimir.

**Rationale:** Prevent conflation of the agentic software development framework with Mimir's own future agentic capabilities.

A family member using the current deployment locally remains an ordinary personal user. Future remote family access requires separate architectural approval.

**Traceability:** D01-09–D01-10, D01-20, D01-22, SYS-CON-001.

#### 4.2 downstream decisions and closure

| Concern | Design section |
|---|---|
| Authentication mechanisms and credential protection | Section 8 |
| Detailed application roles and permission enforcement | Section 8 |
| Administrative authentication mechanism | Sections 8, 10 and 11 |
| Provider authorization protocols | Sections 6, 8 and 9 |
| Database-level authorization enforcement | Sections 7 and 8 |
| Account and session data representations | Section 7 and backend SDD |
| Administrative command and interface specifications | Sections 6 and 11 |

Do not select RBAC, ABAC or a particular authorization implementation solely from this actor model. All seven decisions D01-45–D01-51 are owner-approved without additional considerations. The approved actor model establishes authority and responsibility boundaries, not a final authentication, role/permission or infrastructure mechanism or implementation authorization. Preserve all earlier approved requirements, constraints and decisions.

Proceed to Section 4.3 — External systems, establishing the inventory and architectural classification of Mimir's external dependencies using the approved context and human actor boundaries.

### 4.3 External systems

**Status:** Approved (D01-52–D01-59; owner review 2026-12-27). Logical dependency roles, classification, capability criticality and scope are approved. Detailed system ownership, dependency responsibilities, environmental prerequisites, integration contracts, selected technology/configuration, deployment units and feasibility evidence remain downstream.

#### Reconciliation and classification

Establish the canonical inventory of external systems and dependencies in Mimir's operating context, distinguishing their architectural roles from technology selections. Reconcile the original backend architecture, operational contract and approved Sections 1–3 and 4.1–4.2.

| Original technology or direction | Architectural role | Revised V1 disposition |
|---|---|---|
| PostgreSQL 18 | Canonical relational persistence | Retained as preferred candidate. |
| Mem0 | Managed-memory provider | Selected initial provider, subject to feasibility verification. |
| Qdrant | Managed-memory vector persistence and retrieval | Candidate behind the memory-provider boundary. |
| Ollama | Local model execution | Preferred initial candidate. |
| Qwen3-Embedding-4B | Local embedding generation | Model candidate for compatibility evaluation. |
| Flyway | Controlled database schema migrations | Candidate. |
| Docker Compose | Single-host deployment composition | Candidate. |
| External inference services | Remote model execution | Revised direction supports individually authorized local and remote workload configurations. |

The revised architecture distinguishes locally hosted external dependencies from externally hosted services. Technology names here are reconciliation inputs, not new selections or verification results.

| Classification | Meaning |
|---|---|
| Core runtime dependency | Required for safe core application operation. |
| Capability runtime dependency | Required for a particular supported capability, but not necessarily every operation. |
| Conditional external service | Required only when the applicable configured capability is selected. |
| Operational dependency | Required for installation, configuration, upgrades, backup or recovery rather than ordinary continuous execution. |
| Environmental dependency | Operating-system, hardware, storage or communication resources supporting the deployment. |
| External interacting system | Interacts with Mimir without being a mandatory backend runtime dependency. |

A required product capability does not make its supporting dependency necessary for every operation. External dependencies are not necessarily separate processes, containers or network services. Independent clients are external to the backend boundary and are not required for backend implementation, operation or independent verification.

#### Logical external dependency architecture

```mermaid
flowchart TD
    C["Compatible local clients"] --> B["Mimir backend"]

    subgraph LOCAL["Locally hosted runtime dependencies"]
        DB["Canonical relational persistence"]
        MM["Managed-memory provider"]
        MS["Provider-managed storage and indexing"]
        LR["Local model runtime"]
    end

    B --> DB
    B --> MM
    MM --> MS
    B --> LR
    MM -.->|"Applicable local workloads"| LR

    subgraph REMOTE["Conditional external services"]
        RI["Remote inference services"]
        AU["Provider authorization and entitlements"]
    end

    B -->|"Selected owner-authorized workloads"| RI
    B -.-> AU
    MM -.->|"Conditional memory generation"| RI

    subgraph OPS["Operational and environmental dependencies"]
        MIG["Schema migration mechanism"]
        HOST["Host environment and protected storage"]
        BACKUP["Protected backup destination"]
        ART["Software and model artifact sources"]
    end

    MIG --> DB
    HOST -.-> LOCAL
    DB -.->|"Coordinated recovery"| BACKUP
    MS -.->|"Coordinated recovery"| BACKUP
    ART -.->|"Explicit provisioning"| HOST

    classDef core fill:#dbeafe,stroke:#2563eb,color:#172554
    class B core
```

Logical dependency view, not a physical topology, direct implementation call graph, or prescribed backup mechanism. The conditional memory-generation relationships remain subject to approved provider configuration, individual authorization, security and compatibility requirements. All recovery interactions remain under approved coordinated backup/restoration procedures. Preserve Section 4.1 boundary interpretations and loopback-only inbound scope.

#### Canonical external-system inventory

| External system or dependency role | Classification | V1 direction |
|---|---|---|
| Canonical relational persistence | Core runtime | Mandatory |
| Managed-memory provider | Capability runtime | Mandatory product capability |
| Provider-managed storage and indexing | Capability runtime | Required according to selected memory provider |
| Local model runtime | Capability runtime | First-class local inference required |
| Remote inference service | Conditional external service | First-class remote inference required |
| Remote provider authorization and entitlement mechanisms | Conditional external service | Required as applicable to selected connection |
| Schema migration mechanism | Operational | Required |
| Deployment tooling | Operational | Required |
| Protected backup storage | Operational | Required for backup and recovery |
| Software and model artifact sources | Operational | Conditional during provisioning and upgrades |
| Host operating environment | Environmental | Required |
| Compatible client applications | External interacting system | Independent of backend acceptance |

This is the logical inventory of external dependency roles, not a count of independently deployed processes or containers. Detailed technologies, integration mechanisms and deployment units are downstream.

#### Locally hosted runtime dependencies

**Canonical relational persistence — core runtime dependency.** Provides durable storage and applicable transactional/authorization enforcement mechanisms for Mimir-owned authoritative information: user identities and authentication state, projects and conversation archives, immutable committed history, durable execution and operation state, background-work coordination and applicable consistency constraints. Mimir owns the meaning, relationships and lifecycle of canonical information, while the persistence system provides mechanisms through which required guarantees are realized. PostgreSQL remains the preferred candidate; no final version, schema, role, access mechanism or transaction implementation is established here. Where required canonical persistence cannot be accessed safely, Mimir must not advertise core readiness or accept operations requiring durable persistence (SYS-QA-041, SYS-QA-055–SYS-QA-062, SYS-CON-009, SYS-CON-014).

**Managed-memory provider — capability runtime dependency.** Supplies extraction of relevant knowledge from eligible committed turns, consolidation/correction of managed memories, durable provider-owned persistence/indexing, semantic retrieval, current-memory enumeration and applicable recovery/portability capabilities. Mem0 remains the selected initial provider subject to capability and compatibility verification. Mimir retains canonical archive, context assembly, authorized integration and durable ingestion coordination responsibilities and does not duplicate provider-managed operations. A provider outage need not make canonical history or independently operable capabilities unavailable; apply approved degraded-context and durable-ingestion policies (D01-17, D01-23, SYS-FR-063–SYS-FR-081, SYS-CON-008–SYS-CON-009).

```mermaid
flowchart TD
    A["Mimir backend: canonical archive, context assembly and ingestion coordination"]
    A --> I["Provider-neutral memory boundary"]
    I --> M["Managed-memory provider"]
    M --> E["Extraction and consolidation"]
    M --> R["Semantic retrieval"]
    M --> S["Provider-owned storage"]
    M --> X["Index management"]
```

Conceptual responsibility view; not a final internal provider or Mimir component diagram.

**Provider-managed storage and indexing — capability runtime dependency subordinate to managed-memory provider.** The original Qdrant selection is retained as a candidate, not a mandatory independent backend dependency. Mimir depends on managed-memory capabilities rather than the internal vector representation of a specific framework.

| Architectural relationship | V1 direction |
|---|---|
| Backend to memory provider | Explicit provider-neutral integration |
| Memory provider to its storage | Provider-owned integration |
| Backend directly to Qdrant | Not an approved application access path |
| Alternative memory provider using different storage | Permitted subject to compatibility and controlled migration |

For example, a future compatible memory framework may use PostgreSQL with vector extensions or another storage mechanism without fundamental redesign of Mimir's conversation, context and execution architecture. No approval of alternative storage technology or universal lossless migration. Validate actual storage durability, isolation, recoverability and embedding compatibility (D01-23, SYS-FR-065–SYS-FR-066, SYS-FR-075, SYS-QA-112–SYS-QA-114).

**Local model runtime — capability runtime dependency.** Supplies locally hosted model execution. Treat conversation generation, memory generation and embedding generation as independent logical workloads rather than separate mandatory external services. A compatible runtime may serve multiple workloads using independently configured models and appropriate resource limits. Additional runtime instances or embedding-specific engines require justification against compatibility, capacity or operational requirements. V1 embeddings remain local; neither remote conversational generation nor separately authorized remote memory generation implicitly changes the embedding configuration. Ollama remains the preferred initial candidate, subject to compatibility and hardware verification (SYS-FR-030–SYS-FR-032, SYS-FR-042, SYS-FR-071, SYS-FR-075, SYS-QA-160–SYS-QA-162).

#### Conditionally required external services

**Remote inference services — conditional external service.** Supply model execution outside the self-hosted deployment. Support required usage-based inference and preferred subscription-backed inference subject to officially authorized feasibility.

| Provider access model | Architectural treatment |
|---|---|
| Subscription-backed inference | Preferred for owner's personal use, subject to officially authorized and feasible integration. |
| Usage-based inference | Required alternative using individually authorized, separately billed credentials. |

These are different authorization/consumption mechanisms, not necessarily different inference architectures. Multiple compatible providers may implement them differently; provider integration must accommodate differences without spreading vendor-specific behavior throughout Mimir. First-class remote inference is a required supported V1 capability, but no externally hosted service may become an unconditional dependency of core or fully local operation. Preserve explicit provider selection and no automatic alternate provider or billable fallback (SYS-FR-033–SYS-FR-047, SYS-CON-004–SYS-CON-005).

**Provider authorization and entitlements — conditional external service.** Separate logically from model execution. Depending on the connection, applicable roles may include establishing user authorization, validating credentials, renewal where supported and necessary, determining accessible models or subscription entitlements and enforcing provider-specific usage limits. This does not require a separate external authorization service deployment or imply a particular provider protocol.

| Identity or authorization concern | Authority |
|---|---|
| Mimir authentication | Mimir |
| Mimir resource ownership | Mimir |
| Provider connection ownership within Mimir | Mimir |
| External provider credential validity | External provider |
| Subscription eligibility and usage entitlements | External provider |
| Actual external usage and billing | External provider |

An authenticated Mimir account is not automatically authorized for remote inference; remote provider authorization does not establish Mimir authentication. No external identity-management service is required for Mimir's own fully local authentication (SYS-FR-004, SYS-FR-013, SYS-FR-036–SYS-FR-037, D01-49).

#### Operational and environmental dependencies

| Operational dependency role | Purpose | Required during ordinary runtime? |
|---|---|---|
| Schema migration mechanism | Establish and upgrade compatible database schemas | No |
| Deployment tooling | Install, configure and manage deployed components | Not as a separate mandatory application service |
| Protected backup destination | Retain coordinated recovery artifacts | Only for applicable backup and restoration operations |
| Software artifact sources | Obtain approved dependency and application versions | No, after provisioning |
| Model artifact sources | Obtain explicitly selected model resources | No, after provisioning |

Flyway and Compose remain candidates for their respective operational roles. No continuously running Flyway service, permanently connected artifact registry or externally hosted backup platform is required. Preserve explicitly authorized provisioning and approved data-preserving lifecycle/recovery policies.

| Environmental resource | Architectural purpose |
|---|---|
| Supported operating system | Execute application and infrastructure software. |
| Processor, memory and storage | Provide bounded computational and persistence capacity. |
| Supported acceleration | Efficient local model execution where verified. |
| Local networking | Enable private service communication. |
| Outbound internet connectivity | Conditional remote inference and explicit provisioning. |
| Protected secret storage | Protect deployment and provider authorization information. |
| Timekeeping facilities | Support expiration, execution coordination and performance measurement. |

These are environmental capabilities, not automatically separate external software services. Protected secret storage, for example, does not require a dedicated secret-management server. Exact platform prerequisites, storage/security mechanisms and operational configuration remain downstream.

#### Dependency criticality and failure behavior

| Dependency unavailable | Expected architectural effect |
|---|---|
| Canonical persistence | Core readiness unavailable for operations requiring authoritative state. |
| Managed-memory provider | Explicit degradation or unavailability of affected memory capabilities. |
| Provider-managed storage | Degradation or unavailability of affected memory operations. |
| Local generation model | Affected local generation unavailable. |
| Local embedding workload | Affected memory retrieval and ingestion degraded or unavailable. |
| Remote inference service | Selected remote inference unavailable. |
| External provider authorization | Affected remote connection unavailable. |
| Software or model artifact repository | Provisioning or updates may be unavailable; previously provisioned local operation remains independent. |
| Backup destination | Backup or restoration cannot proceed safely. |
| Future CLI/TUI client | Backend remains independently operable and verifiable. |

Apply approved SYS-QA-041–SYS-QA-046 and Section 2.4/2.5 failure, readiness and safe-degradation policies, including fail-closed ownership/integrity and mandatory-context boundaries. A shared model runtime failure may affect several workloads simultaneously; logical workload separation does not establish physical failure isolation. Exact health, failure detection, recovery and diagnostic mechanisms remain for Sections 6, 8–11 and backend SDD. No synthetic paid-provider health check.

#### Required dependency roles by operating profile

| Dependency role | Fully local | Hybrid with local memory generation | Hybrid with remote memory generation |
|---|---|---|---|
| Canonical persistence | Required | Required | Required |
| Managed-memory provider | Required | Required | Required |
| Provider-managed storage | Required | Required | Required |
| Local conversational model | Required | Not needed for this profile | Not needed for this profile |
| Local memory-generation model | Required | Required | Not needed for this profile |
| Local embeddings | Required | Required | Required |
| Remote conversational provider | Not required | Required | Required |
| Remote memory-generation provider | Not required | Not required | Required |
| External provider authorization | Not required | Required | Required |

This matrix identifies what the illustrative configured profiles consume, not an exhaustive supported platform/model matrix, and does not remove the product-level obligation to support fully local and remote inference. The last profile remains subject to actual compatibility verification and individually authorized remote memory-generation connections. Preserve approved Sections 2.3, 2.5, 3.11 and SYS-CON-004–SYS-CON-005.

#### Dependencies excluded from mandatory V1 infrastructure

| External system | V1 disposition |
|---|---|
| Redis or separate distributed message broker | Not required by default. |
| PgBouncer or PgCat | Not required by default; revisit demonstrated need. |
| Kubernetes | Excluded. |
| Distributed coordination services | Excluded. |
| Service mesh | Not required. |
| Enterprise identity provider | Not required. |
| Dedicated external secret-management service | Not required. |
| Centralized observability stack | Not required. |
| Externally hosted managed-memory service | Not part of the approved self-hosted memory direction. |
| Agent tool servers and MCP infrastructure | Deferred. |

Introducing optional additional dependencies requires justified architectural decisions consistent with approved V1 scope and change control. This list does not prohibit lightweight libraries or operating-system facilities legitimately satisfying approved requirements.

#### D01-52 — External-system inventory and classification

**Decision:** The SAD MUST identify external systems according to their logical architectural roles, applicable capabilities and operational dependencies. External-system classification MUST NOT imply a specific technology, process, container or independently deployed service.

**Rationale:** Preserve implementation independence and distinguish mandatory dependencies from conditional interactions.

**Traceability:** D01-42, SYS-QA-172, SYS-CON-002.

#### D01-53 — Canonical relational persistence dependency

**Decision:** Mimir MUST depend on a compatible durable relational persistence mechanism for authoritative application information and approved transactional guarantees.

Canonical persistence MUST be distinguished from provider-managed memory storage.

**Rationale:** Establish explicit authoritative persistence and consistency boundaries.

**Traceability:** SYS-QA-041, SYS-QA-055–SYS-QA-062, SYS-CON-009, SYS-CON-014.

#### D01-54 — Encapsulated managed-memory dependencies

**Decision:** Managed-memory provider dependencies, including their storage and indexing mechanisms, MUST remain encapsulated within the designated managed-memory integration boundary.

Mimir MUST NOT depend directly on provider-specific vector storage representations for canonical application behavior.

**Rationale:** Maintain independent provider substitution and avoid developing competing authoritative memory representations.

**Traceability:** D01-17, D01-23, SYS-FR-063–SYS-FR-081, SYS-CON-008–SYS-CON-009.

#### D01-55 — Local model-runtime and embedding dependencies

**Decision:** The architecture MUST identify local conversational, memory-generation and embedding workloads independently of their particular runtime placement.

V1 MUST preserve first-class local execution and local embedding generation. Additional runtime instances or specialized engines SHOULD be introduced only where justified by approved requirements.

**Rationale:** Preserve workload composability, hardware flexibility and proportionate infrastructure.

**Traceability:** SYS-FR-032, SYS-FR-042, SYS-FR-075, SYS-QA-160–SYS-QA-162.

#### D01-56 — Conditional remote inference and authorization dependencies

**Decision:** Remote inference and external provider authorization MUST be treated as conditional dependencies of the applicable owner-authorized workload. They MUST NOT become unconditional dependencies of Mimir authentication, canonical information management or fully local operation.

**Rationale:** Preserve local-first autonomy while enabling independently authorized remote inference.

**Traceability:** SYS-FR-004, SYS-FR-013, SYS-FR-033–SYS-FR-043, SYS-CON-004–SYS-CON-005.

#### D01-57 — Operational and environmental dependency separation

**Decision:** The architecture MUST distinguish continuously required application dependencies from operational tooling, protected recovery resources, provisioning dependencies and host environmental capabilities.

A dependency required for installation or upgrades MUST NOT automatically become a required continuous runtime service.

**Rationale:** Minimize operational overhead and preserve internet-independent operation after provisioning.

**Traceability:** SYS-FR-138–SYS-FR-144, SYS-QA-163–SYS-QA-171.

#### D01-58 — Capability-aware dependency criticality

**Decision:** External dependencies MUST be classified according to their effect on core readiness and independently supported capabilities. Dependency failure MUST be contained wherever safe continued operation is possible.

Logical dependency separation MUST NOT be represented as verified physical failure isolation without supporting evidence.

**Rationale:** Establish realistic availability and recovery boundaries.

**Traceability:** SYS-QA-041–SYS-QA-046, SYS-QA-144, D01-29.

#### D01-59 — Proportionate external dependencies

**Decision:** External dependencies MUST be justified by approved V1 architectural responsibilities. Mimir MUST NOT introduce additional runtime infrastructure solely for speculative scalability, future agentic functionality or unnecessarily elaborate operational mechanisms.

Compatible clients and development or verification tooling MUST NOT become prerequisites for ordinary backend operation.

**Rationale:** Preserve the simplicity and resource efficiency of the self-hosted architecture.

**Traceability:** D01-24, SYS-QA-100, SYS-QA-172, SYS-CON-001–SYS-CON-002, SYS-CON-020.

#### 4.3 downstream decisions and closure

All eight decisions D01-52–D01-59 are owner-approved without additional considerations. The logical inventory, classification and criticality establish dependency roles, not final technology versions, physical topology, process count or implementation authorization. Preserve all earlier approved requirements, constraints and decisions, particularly independent provider boundaries, local embeddings, fully local operation, user-owned remote authorization, D01-25, coordinated recovery, proportionate single-host deployment and targeted verification.

Detailed ownership and external responsibilities remain for Sections 4.4–4.5; environmental prerequisites for Section 4.6; internal decomposition and integration for Sections 5–6; data and security enforcement for Sections 7–8; technology selection, deployment placement, health and operations for Sections 9–11; conformance and feasibility evidence for Section 13 and backend SDD.

Proceed to Section 4.4 — System boundary, establishing the formal responsibility and ownership boundaries between Mimir, clients, external dependencies, the operating environment and excluded V1 functionality.

### 4.4 System boundary

**Status:** Approved (D01-60–D01-67; owner review 2026-12-27). System responsibility classification, application authority, delegated behavior, independent clients, environmental responsibilities, cross-boundary accountability and V1 exclusions are approved. Detailed dependency obligations, environmental assumptions, internal decomposition and realization remain downstream.

#### Responsibility classification and reconciliation

Define the boundary of Mimir-owned software and authoritative application behavior independently of the operational deployment boundary. Preserve the original design's canonical backend, provider-managed memory and independent clients, as amended by approved Sections 1–3 and 4.1–4.3. In particular, preserve the provider-neutral local/remote inference direction, independently substitutable memory integration, non-destructive V1 lifecycle, single-host operation and loopback-only client ingress.

| Responsibility classification | Architectural meaning |
|---|---|
| Mimir-owned | Application policies, authoritative information, coordination and integration for which Mimir is accountable. |
| Delegated dependency | Behavior supplied through a designated external dependency contract; Mimir remains accountable for its integration. |
| Client-owned | Presentation, interaction and applicable client-local state, outside the backend's software ownership. |
| Environment-owned | Host operating-system, hardware, infrastructure and environmental capabilities supporting the deployment. |
| Excluded | Functionality not authorized for V1, even if accommodated by the architecture for later evolution. |

The classification is about responsibility, not process placement. A provider library running in the Mimir process remains a delegated dependency. A separate process or storage system does not inherently own the meaning of information persisted through it. A locally hosted external dependency can belong to the operational deployment without becoming Mimir-owned software.

#### Logical responsibility boundary

```mermaid
flowchart TD
    U["Personal user"] --> C["Independent compatible client"]
    A["Deployment administrator"] --> M
    C <-->|"Canonical interface"| M
    subgraph MIMIR["Mimir-owned backend responsibility"]
        M["Application policies, authorization, canonical information, working context and execution coordination"]
    end
    M --> DB["Relational persistence"]
    M --> MM["Managed-memory provider"]
    M --> LR["Local model execution"]
    M --> RR["Selected remote model execution"]
    M -.-> PA["Provider authorization and entitlement"]
    MM --> MS["Provider-managed storage and indexing"]
    MM -.->|"Configured workload integration"| LR
    MM -.->|"Conditional authorized generation"| RR
    H["Host environment and protected operational resources"] -.-> M
    H -.-> DB
    H -.-> MM
    H -.-> LR
```

Conceptual ownership view only. The administrator relationship denotes restricted administrative operations, not unrestricted access to application information. Remote interactions remain conditional on approved owner-authorized workload configurations; local embeddings remain local. The diagram is not an internal component decomposition, network topology, trust-zone diagram or complete integration call graph. Physical realization and detailed security boundaries remain downstream.

#### Mimir-owned application responsibilities

| Functional domain | Mimir-owned authority and responsibility |
|---|---|
| Identity and accounts (2.1) | Independent application identity, authentication, resource authorization, supported session/account lifecycle and association of user-owned provider connections. |
| Conversation management (2.2) | Projects, instructions, canonical conversation history, immutable committed messages, branch semantics, archive and restoration, concurrent mutation integrity. |
| Model inference (2.3) | Provider-neutral model discovery, selection and validation, workload configuration, authorized provider integration and normalized results/provenance. |
| Context management (2.4) | Authorized source selection, instruction precedence, branch-aware history, deterministic working-context assembly, budgeting and diagnostics. |
| Long-term memory (2.5) | Provider-neutral integration, committed-turn eligibility, durable ingestion coordination, owner-scoped retrieval and browsing, and authorized use of retrieved memory in working context. |
| Execution management (2.6) | Durable operation acceptance, execution lifecycle, coordination, admission, cancellation, recovery, reconciliation and authoritative outcomes. |
| Client interaction (2.7) | Canonical authenticated interface and contracts, resource and operation semantics, execution inspection/observation and structured errors. |
| Data lifecycle (2.8) | Canonical retention and lifecycle policies, bounded operational cleanup, coordinated backup/restoration, authorized retrieval/export and controlled migration. |
| Administration (2.9) | Deployment definitions and validation, restricted administrative operations, configuration and health visibility, maintenance and recovery coordination. |

A dependency may implement mechanisms that enforce or support an application guarantee. This does not transfer ownership of Mimir's application policy. For example, access-control decisions and owner-scoped persistence controls are complementary enforcement layers, not independently evolving authorization policies. A persistence transaction realizes a canonical state transition; it does not define the application meaning of that transition.

#### Managed-memory responsibility boundary

The designated managed-memory provider owns extraction, consolidation/correction, managed-memory persistence, indexing and semantic retrieval. Mimir owns eligibility of exact committed conversation turns, durable ingestion obligations, authorized integration, retrieval requests, context selection and budgeting. The provider may conclude that an eligible turn produces no useful memory change. It may consolidate provider-managed knowledge without changing committed conversation history.

| Operation | Owner |
|---|---|
| Determine eligibility and identify the committed-turn input | Mimir |
| Coordinate and reconcile delivery of eligible input | Mimir |
| Extract, consolidate and correct managed knowledge | Managed-memory provider |
| Maintain authoritative managed-memory information and indexes | Managed-memory provider |
| Execute semantic search and provide supported current-memory enumeration | Managed-memory provider |
| Enforce applicable owner scope across ingestion and retrieval | Mimir integration and designated dependency enforcement within their respective boundaries |
| Normalize provider results, select authorized context and apply context budget | Mimir |

Mimir retains the canonical conversation archive and applicable ingestion/operation evidence; this evidence is not a second authoritative memory store. Independent memory integration does not imply an additional application-specific extraction, importance-scoring, consolidation or vector-index implementation. Application functionality accesses managed memories through the designated provider-neutral boundary rather than through direct provider-specific vector-store queries. Provider compatibility, ownership enforcement, detection of ambiguous side effects, recovery guarantees and portability must be verified, not assumed from the existence of an adapter.

Provider-controlled consolidation/correction is distinct from deferred user-directed destructive memory lifecycle functionality. Preserve D01-25 and the approved memory requirements.

#### Inference computation and outcome authority

Mimir owns application authorization, model and connection selection, configuration validation, working-context construction, durable operation acceptance/coordination, normalization, and authoritative finalization. The selected inference runtime or service owns model computation and provider-specific generation; applicable remote entitlement and usage information originates from the external provider.

```mermaid
flowchart LR
    A["Durably accepted execution"] --> C["Authorized working context"]
    C --> P["Selected inference provider computes output"]
    P --> N["Mimir normalizes provider outcome"]
    N --> F["Mimir performs authoritative finalization"]
    F --> S["Canonical successful outcome"]
```

Illustrative successful path, not a complete execution sequence or lifecycle. Provider-reported completion and provisional output are distinct from successful canonical finalization. Mimir owns authoritative terminal outcomes and applicable durable state/ingestion obligations; it must preserve ambiguity and recover safely if a provider or persistence boundary fails. Providers cannot independently establish a committed assistant response, authoritative successful execution, or eligible ingestion obligation. This applies equally to local and remote inference and preserves standalone inference isolation.

#### Independent client responsibility boundary

Compatible clients are independent applications using the canonical backend interface. The CLI/TUI and future web client have their own design boundaries. Client implementation is not a prerequisite for backend acceptance or independent testing.

| Backend authority | Client responsibility |
|---|---|
| Canonical identities, authentication and resource authorization | Obtain and use authorized sessions; protect applicable local credentials under the client design. |
| Canonical conversation, project and branch state | Present information, initiate supported operations and maintain client-local navigation/selection/preferences as applicable. |
| Model and context policy, provider authorization and integration | Present available selections and submit supported user choices. |
| Durable operation acceptance, execution lifecycle and authoritative outcomes | Initiate, recover, observe and cancel through canonical operations; present authoritative state and provisional output appropriately. |
| Managed-memory integration and authorized browsing | Present supported memory information without implementing a parallel memory engine or archive. |

Clients do not duplicate the application's authoritative history, execution lifecycle, context policy, resource authorization or provider integration for Mimir operations. They do not bypass the canonical interface by using direct persistence, memory-provider or runtime calls to perform Mimir application operations. This boundary does not prohibit authorized host-level infrastructure maintenance performed in the distinct operator context. Client contract and detailed security/local-state realization remain downstream and in the respective client SDDs.

#### Information ownership and authority

Personal ownership and architectural information authority are different concepts. Users own their personal information; the following assignments identify which architectural boundary establishes authoritative application state and semantics.

| Information | Authority |
|---|---|
| Accounts, sessions, resource ownership and application preferences | Mimir application |
| Projects, instructions, canonical conversation history and branch relationships | Mimir application |
| Accepted-operation identities, execution state and ingestion obligations | Mimir application |
| Managed-memory state and provider-managed indexes | Designated managed-memory provider |
| Provider connection association and applicable deployment/workload policies | Mimir application under user and administrator authority boundaries |
| External provider identity, entitlement and provider-reported usage | Applicable external provider |
| Working-context policy and assembled execution context | Mimir application |
| Host configuration and infrastructure resources | Authorized deployment/host operator and applicable environment mechanisms |
| Diagnostic, cached and exported representations | Derived information; no independent authority over the canonical source |

Preserve the approved distinction between authoritative and diagnostic information, including audience-scoped access. Representation in a database, backup, cache, provider result or client display does not independently transfer authority. Information architecture, persistent schemas and detailed security enforcement remain downstream.

#### Operating-environment responsibility boundary

Mimir owns installation/deployment definitions, validation, operational integration, configuration interpretation, secret protection, controlled backup/restoration coordination, compatibility checks and applicable bounded policies necessary to fulfill approved system requirements. The operating environment supplies OS resources, storage, network and protected facilities, hardware and compute capabilities. Mimir uses these resources without becoming a general-purpose infrastructure manager, hardware scheduler or cluster orchestrator.

| Mimir responsibility | Environmental or delegated mechanism |
|---|---|
| Validate deployment prerequisites and configuration | Supported host platform, hardware, runtime and deployment tooling |
| Enforce loopback-only ingress and applicable protected communications | Host networking and communication facilities |
| Protect credentials and deployment secrets | Approved protected environmental secret facilities and configuration |
| Coordinate complete validated recovery | Protected storage, environmental capacity and compatible dependency recovery mechanisms |
| Apply bounded workload and operational policies | Available compute, storage and operating-system resource controls |

Do not assume environmental guarantees merely because a host has a particular OS or hardware family. Verify supported configurations and their compatibility in later sections. No additional general-purpose infrastructure management is authorized.

#### Cross-boundary accountability and authorization

| Integration boundary | Required responsibility preservation |
|---|---|
| Compatible client to Mimir | Canonical authenticated interface, owner-scoped authorization and authoritative application outcomes. |
| Mimir to canonical persistence | Applicable owner-scoped access, transactional integrity, durable state and safe recovery. |
| Mimir to managed-memory provider | Owner-scoped input and retrieval, durable ingestion coordination, compatibility and recoverability; no competing memory authority. |
| Managed-memory provider to its storage/index mechanisms | Provider encapsulation, ownership preservation and applicable recoverability guarantees. |
| Mimir/delegated workloads to designated local model runtime | Approved workload configuration, isolation, local privacy and bounded resource policy. |
| Authorized workload to remote provider | Selected owner-authorized connection, applicable data boundaries, protected communications and normalized provider outcomes. |
| Administrator to Mimir | Restricted administrative operations within approved actor authority. |
| Deployment and dependencies to recovery resources | Coordinated, protected and validated backup/restoration. |

Delegation does not waive system requirements. Validate the assurances of the selected mechanism and preserve the application's obligations when a dependency fails, returns ambiguous outcomes or becomes unavailable. Remote selection and user-owned provider authorization remain governed by approved SYS-FR-043; this boundary does not introduce a separate data-transfer consent workflow. Detailed trust boundaries, credential and transport mechanisms, dependency assurances, interface contracts and operational recovery procedures remain allocated to later architectural sections and the backend SDD.

#### Explicit V1 exclusion boundary

All approved Section 1 scope exclusions and D01-25 remain binding. In particular, current V1 responsibility does not include a competing custom memory engine, custom model runtime or vector database, agent harness/skills/tools/MCP integration, additional RAG functionality, permanent user-data deletion/purge, shared provider credentials or billing, enterprise identity federation, multi-host orchestration, or implementation of the independent web client. Independent client designs and future agentic extensibility remain accommodated without authorizing deferred implementation.

These examples clarify existing scope, not a replacement for the approved scope inventory. An extension boundary, adapter, dependency role or future evolution scenario does not authorize an excluded capability.

#### Architectural conformance examples

The following examples clarify the responsibility assignments rather than prescribe components or new requirements.

| Example | Evaluation |
|---|---|
| Application context assembly directly queries the managed-memory vector store rather than the designated provider boundary. | Non-conforming: bypasses encapsulated provider ownership. |
| Conversation processing implements independent extraction/consolidation in parallel with the memory provider. | Non-conforming: competing managed-memory authority. |
| A client maintains an independent authoritative archive or implements branch rules instead of using canonical backend semantics. | Non-conforming: duplicates application authority. |
| A provider reports generation completion and the client reports authoritative success before Mimir finalizes the execution. | Non-conforming: confuses provider outcome with canonical outcome. |
| An administrator uses another user's subscription credentials as a shared inference fallback. | Non-conforming: violates user-owned authorization and isolation. |
| An adapter normalizes owner-scoped memory search results for authorized context assembly. | Conforming responsibility allocation, subject to approved integration guarantees. |
| Mimir durably records an eligible ingestion obligation while leaving extraction and consolidation to the provider. | Conforming responsibility allocation. |
| Relational constraints or scoped access controls enforce Mimir-owned canonical integrity policies. | Conforming responsibility allocation, subject to verification. |
| Mimir validates selected inference capabilities before accepting the applicable execution. | Conforming responsibility allocation. |

#### D01-60 — Formal system responsibility classification

**Decision:** Mimir MUST establish explicit responsibility boundaries distinguishing Mimir-owned application behavior, delegated dependency behavior, client-owned responsibilities, operating-environment responsibilities and excluded functionality. Responsibility ownership MUST NOT be inferred solely from process, container or storage placement.

**Rationale:** Establish clear responsibility ownership before defining internal decomposition and deployment units.

**Traceability:** D01-39–D01-44, D01-52, SYS-QA-091–SYS-QA-095.

#### D01-61 — Canonical application ownership

**Decision:** Mimir MUST remain the authoritative owner of its approved application policies, canonical information, access-control decisions, working-context assembly and execution lifecycle. Delegation of implementation mechanisms MUST NOT establish competing authoritative application policies or information representations.

**Rationale:** Preserve a single authoritative application boundary and avoid overlapping sources of truth.

**Traceability:** SYS-QA-055, SYS-QA-095, SYS-CON-009–SYS-CON-010, SYS-CON-014.

#### D01-62 — Managed-memory responsibility delegation

**Decision:** Managed-memory extraction, consolidation, correction, persistence, indexing and semantic retrieval MUST remain delegated to the designated provider. Mimir MUST retain ownership of ingestion eligibility, durable ingestion coordination, authorization, provider integration and working-context assembly without implementing a competing memory engine.

**Rationale:** Preserve managed memory as a composable, independently substitutable capability without duplicating provider behavior or state.

**Traceability:** D01-17, D01-23, D01-54, SYS-FR-063–SYS-FR-081, SYS-CON-016.

#### D01-63 — Inference execution and authoritative outcome separation

**Decision:** Model computation and provider-specific generation MUST remain delegated to the selected inference runtime or service. Mimir MUST retain authority over execution acceptance, model-selection policy, context assembly, normalized outcomes and authoritative finalization. Provider-reported completion MUST NOT independently establish canonical successful execution.

**Rationale:** Preserve provider neutrality, execution integrity and consistent outcomes across local and remote model workloads.

**Traceability:** SYS-FR-030–SYS-FR-047, SYS-FR-082–SYS-FR-103, SYS-CON-014.

#### D01-64 — Independent client responsibility boundary

**Decision:** Compatible clients MUST remain independently designed and responsible for presentation, interaction and applicable client-local state. Clients MUST use the canonical backend interface for authoritative application operations and MUST NOT duplicate backend application policies or bypass designated infrastructure boundaries.

**Rationale:** Maintain independent client evolution and backend acceptance without duplicating canonical behavior.

**Traceability:** D01-19, D01-40, SYS-CON-020.

#### D01-65 — Operating-environment responsibility boundary

**Decision:** Mimir MUST own deployment definitions, validation and operational integration necessary to satisfy approved requirements. Underlying operating-system, hardware and infrastructure capabilities remain environmental responsibilities. Mimir MUST NOT introduce general-purpose infrastructure management functionality beyond the approved operational scope.

**Rationale:** Keep deployment responsibilities explicit and proportionate to the single-host V1 architecture.

**Traceability:** D01-24, D01-57, SYS-QA-172.

#### D01-66 — Cross-boundary accountability and authorization

**Decision:** Mimir MUST preserve applicable authorization, information integrity and recovery obligations across all designated integration boundaries. Delegating an operation to an external dependency MUST NOT remove Mimir's responsibility to verify that the integration satisfies allocated system requirements.

**Rationale:** Prevent gaps in security, durability and recovery obligations at dependency boundaries.

**Traceability:** D01-43–D01-44, SYS-QA-065–SYS-QA-066, SYS-QA-076–SYS-QA-079, SYS-CON-006–SYS-CON-009.

#### D01-67 — Explicit V1 system exclusion boundary

**Decision:** Functionality excluded by the approved V1 scope MUST remain outside Mimir's implementation responsibility boundary. Architectural provision for future evolution MUST NOT be interpreted as authorization to implement deferred capabilities.

**Rationale:** Preserve the approved product scope and avoid speculative implementation and infrastructure.

**Traceability:** D01-20, D01-25, D01-33, SYS-CON-001.

#### 4.4 downstream decisions and closure

All eight decisions D01-60–D01-67 are owner-approved without additional considerations. This section establishes responsibility and authority boundaries, not new technology selections, final interfaces, internal components or implementation authorization. Preserve all approved requirements, constraints and prior decisions.

Detailed assurances expected from external dependencies and corresponding integration obligations remain for Section 4.5; environmental prerequisites for Section 4.6; internal decomposition and dependency relationships for Section 5; integration contracts, information architecture and trust enforcement for Sections 6–8; technology and deployment realization and operational resilience for Sections 9–11; future evolution and conformance for Sections 12–13 and detailed backend design in the SDD.

Proceed to Section 4.5 — External dependency responsibilities, establishing expected dependency assurances, Mimir integration obligations and how compatibility and conformance are to be demonstrated without prematurely selecting implementation mechanisms.

### 4.5 External dependency responsibilities

**Status:** Approved (D01-68–D01-78; owner review 2026-12-27). Dependency assurance contracts, canonical persistence, managed memory, embeddings, local/remote inference, failure and side-effect accountability, operational guarantees, recoverability, substitution and evidence-based conformance are approved. Technology-specific compatibility, implementation and acceptance evidence remain downstream.

#### Reconciliation and purpose

Section 4.3 identifies the external dependency roles; Section 4.4 establishes their responsibility and information-authority boundaries. Section 4.5 identifies the assurances required from those dependencies, Mimir's corresponding integration obligations, and how conformance is established.

Reconcile the original `backend/ARCHITECTURE.md`, `backend/DATABASE_DESIGN.md`, `backend/OPERATIONS.md`, `PROMPT_AND_MEMORY_CONTRACT.md` and `docs/decisions/FINAL_V1.md` with approved Sections 1–3 and 4.1–4.4.

| Original design | Revised architectural disposition |
|---|---|
| PostgreSQL 18 canonical persistence | Retain transactional, durability and isolation assurances as mandatory responsibilities. |
| Flyway schema management | Retain controlled, independently verifiable migration responsibilities. |
| Mem0 complete managed-memory operations | Retain provider-owned memory lifecycle; strengthen isolation and compatibility verification. |
| Qdrant semantic memory storage | Retain as an encapsulated memory-provider dependency, not direct application access. |
| Ollama local runtime | Retain as preferred initial candidate within a replaceable local inference boundary. |
| Qwen3-Embedding-4B embedding model | Retain as candidate subject to verified model/index compatibility. |
| Primarily local inference | Extend to first-class local and remote inference with independent user-owned authorization. |
| Asynchronous memory ingestion with retry/reconciliation | Retain; distinguish delivery guarantees from provider-side mutation guarantees. |
| Coordinated relational and managed-memory backups | Retain, encompassing required provider-owned persistent state and compatibility metadata. |
| Account and conversation deletion workflows | Destructive lifecycle obligations deferred under D01-25. |
| Actual provider compatibility tests | Retain under approved targeted, risk-based verification. |

The historical technology names do not establish new selections, versions or verified compatibility. In particular, Mem0 remains the selected initial provider subject to feasibility verification, and subscription-backed inference remains subject to officially authorized feasibility.

#### Dependency assurance model

| Assurance dimension | Meaning |
|---|---|
| Dependency-provided guarantee | Capability or guarantee supplied by the selected external technology under its applicable configuration. |
| Mimir-enforced guarantee | Application policy, coordination or integration guarantee for which Mimir remains accountable. |
| Verified integration guarantee | Evidence that the combination of dependency behavior and Mimir integration satisfies allocated system requirements. |

A technology capability claim is not evidence of a verified integration guarantee. Establish applicable capabilities, configuration prerequisites, limitations and assurance evidence. A dependency limitation is not automatically disqualifying if the integration can meet approved requirements without violating architectural boundaries. An unresolved mandatory assurance or incompatible behavior requires explicit disposition through approved governance, not a silent assumption, weakened requirement or unauthorized substitute.

The following illustrative dependency assurance register establishes the documentation convention to be elaborated in the technology-selection and architectural-conformance sections. It does not require a new software framework.

| Dependency role | Required assurance | Responsible enforcement | Evidence |
|---|---|---|---|
| Relational persistence | Atomic transactions | Database mechanism and application transaction boundaries | Actual persistence integration tests |
| Managed-memory provider | User isolation | Provider and Mimir integration | Cross-user actual-provider tests |
| Local runtime | Offline execution | Runtime and deployment configuration | Disconnected execution verification |
| Remote inference/authorization | User-owned authorization | Provider and Mimir connection management | Authorized connection verification |
| Embedding generation | Representation compatibility | Configuration and managed-memory integration | Actual compatibility tests |

#### Canonical relational persistence

Canonical persistence supports authoritative identity, conversation history and execution coordination. Required assurances apply within the designated canonical consistency boundaries.

| Responsibility | Required assurance |
|---|---|
| Transaction management | ACID-compliant transactions within designated canonical consistency boundaries. |
| Durability | Committed information survives supported interruptions and restarts. |
| Referential integrity | Enforce applicable ownership and resource relationships. |
| Concurrency control | Safe concurrent access and conflicting mutation detection. |
| Authorization enforcement | Owner-scoped, least-privilege access. |
| Immutable history | Enforcement of immutable committed conversation content. |
| Execution coordination | Exclusive claims, atomic state transitions and stale-worker protection. |
| Migration compatibility | Controlled, validated schema evolution. |
| Recoverability | Consistent backup and validated restoration. |

The database supplies enforcement mechanisms. Mimir determines application semantics and which mutations participate in atomic consistency boundaries. For example, eligible conversational completion preserves the approved atomic finalization obligation:

```mermaid
flowchart TD
    subgraph TX["One canonical database transaction"]
        A["Commit assistant message"]
        B["Commit successful execution state"]
        C["Create durable memory-ingestion obligation"]
    end
    TX --> D["All commit or all roll back"]
    D -.-> M["Separate asynchronous managed-memory processing"]
```

The transaction does not encompass model execution, remote requests or provider-managed memory mutations. Preserve canonical ACID guarantees without requiring distributed ACID across dependencies. Verify persistence-enforced integrity and authorization under actual supported access roles, transaction mechanisms, schema and connection-reuse configurations. Reusing connections must not transfer a previous operation's authenticated owner scope; testing solely under an unrestricted administrator role does not establish actual runtime isolation. No independent connection pooler is mandated.

#### Managed-memory provider assurances

| Capability | V1 assurance |
|---|---|
| Extraction | Derive relevant knowledge from eligible committed turns. |
| Consolidation | Integrate related information and avoid unnecessary duplication. |
| Correction | Maintain evolving knowledge where new information supersedes earlier information. |
| Persistent storage | Retain managed memories across supported restarts. |
| Semantic retrieval | Return relevant owner-scoped memories. |
| Browsing | Enumerate authenticated users' current memories through the designated integration. |
| Identity | Sufficient identity and ownership information for supported operations. |
| Source provenance | Preserve available and reliable source information. |
| Recovery | Recover all required provider-owned persistent state. |
| Portability | Controlled enumeration for maintenance and compatible migration. |

Mimir verifies these assurances without introducing a competing semantic memory engine. Provider-controlled consolidation/correction remains distinct from deferred user-directed destructive operations. Preserve non-destructive V1 scope, the independence of the canonical conversation archive and provider-managed state, and eventual memory consistency.

**Ownership isolation.** Isolation applies across ingestion, extraction, consolidation, persistence, indexing, retrieval and browsing, not only search filtering. The mere existence of a provider user-identifier argument does not demonstrate effective isolation across those operations.

```mermaid
flowchart TD
    subgraph UA["User A logical ownership boundary"]
        A1["Eligible committed turn"] --> A2["Extraction and consolidation"]
        A2 --> A3["Provider-managed memory"]
        A3 --> A4["Owner-scoped retrieval / browse"]
    end
    subgraph UB["User B logical ownership boundary"]
        B1["Eligible committed turn"] --> B2["Extraction and consolidation"]
        B2 --> B3["Provider-managed memory"]
        B3 --> B4["Owner-scoped retrieval / browse"]
    end
```

Logical ownership view; separate physical stores, indexes or processes per user are not mandated. Missing or inconsistent ownership must fail closed according to approved requirements.

Do not assume that Mem0 or a future substitute guarantees exactly-once ingestion, complete historical provenance after consolidation, stable identities across arbitrary provider migrations, atomic transactions spanning canonical persistence and managed memory, interchangeable relevance scores, or lossless conversion of provider-internal state. Apply safe, approved integration behavior or return unresolved feasibility issues for owner disposition.

**Successful ingestion and semantic outcomes.** A resolved successful ingestion obligation does not imply creation of a new memory record.

| Example input | Illustrative provider outcome |
|---|---|
| User introduces new preference | Create a new memory. |
| User repeats a known preference | No change. |
| User corrects an earlier preference | Consolidate or correct managed knowledge. |
| User asks a general factual question | No relevant personal memory extracted. |

All may represent successful processing. Mimir tracks the processing outcome without independently reimplementing extraction, scoring or consolidation decisions. Assess semantic effectiveness through the approved controlled AI evaluation policy. Preserve eligible exact committed-turn input, per-owner ordered mutation processing, bounded concurrency and durable coordination.

#### Embedding generation and semantic storage

Embedding execution and provider-managed storage/indexing are distinct logical roles whose compatibility is necessary for semantic memory retrieval.

| Dependency role | Required assurances |
|---|---|
| Embedding generation | Compatible embedding representation; sufficiently identifiable model configuration and representation dimensions/characteristics; local execution in V1; meaningful reporting of incompatible input, configuration and execution failure. |
| Provider-managed vector/storage mechanisms | Durable compatible representations, applicable similarity-search behavior, owner-scoped storage and retrieval, provider-managed index maintenance, controlled recovery/migration and prevention or detection of incompatible representation usage. |

Matching dimensions alone do not establish model or representation compatibility.

```mermaid
flowchart TD
    A["Embedding model/configuration A: 2560 dimensions"] --> I["Index compatible with representation A"]
    B["Embedding model/configuration B: 2560 dimensions"] --> V{"Compatibility verified?"}
    V -->|"Yes"| C["Use only under approved compatible configuration"]
    V -->|"No / unknown"| X["Reject incompatible retrieval; controlled migration if approved"]
```

Illustrative configuration compatibility scenario, not a selected model, dimension, index or migration mechanism. Maintain sufficient embedding configuration identity and verify generation/retrieval compatibility. Preserve provider-managed indexing authority: Mimir must not introduce parallel index management or directly query provider-specific storage for application behavior. Exact representation/configuration, migration and compatibility evidence remain for Sections 7 and 9 and backend SDD.

#### Local inference runtime assurances

| Responsibility | Required assurance |
|---|---|
| Execution | Execute supported provisioned local models for applicable approved workloads. |
| Streaming | Output compatible with Mimir streaming requirements. |
| Configuration | Apply supported model and generation parameters. |
| Capability validation | Supply or allow validation of supported workload capabilities. |
| Cancellation | Applicable supported mechanisms and identifiable limitations. |
| Failure reporting | Sufficient information for meaningful normalized failure handling. |
| Resource behavior | Operation within characterized host resource constraints. |
| Privacy | Operation without transmitting user content to remote model services. |
| Offline execution | Applicable operation without internet connectivity after provisioning. |

Do not assume acceleration, model placement, memory management or performance equivalence across runtimes and platforms. Candidate assessment might include Ollama on existing Linux hardware, host-native inference on Apple Silicon or a compatible alternative for Intel hardware; none is established here as a supported configuration. The common architectural workload assurances apply, with actual platform-specific compatibility and resource evidence. No general-purpose runtime scheduler or hardware resource manager is required.

#### Remote inference and authorization assurances

| Responsibility | Required assurance |
|---|---|
| Authorization | Supported use of individually authorized provider credentials or entitlements. |
| Model execution | Compatible generation interface. |
| Streaming | Supported generation streaming semantics. |
| Secure communications | Protected transmission of credentials and applicable owner-scoped inference data. |
| Entitlement enforcement | Provider-managed access, quotas and subscription entitlements. |
| Failure semantics | Sufficient information to distinguish known failures from uncertain outcomes where possible. |
| Usage information | Provider-reported usage when available; truthful reporting of limitations. |
| Cancellation | Supported mechanisms and disclosed limitations. |

Retain independently selected subscription-backed and usage-based authorization paths. Subscription-backed OpenAI integration is subject to officially authorized feasibility and required compatibility verification; unresolved feasibility returns to owner review. Do not circumvent provider authorization. Exhaustion, failure, revocation or unavailability does not authorize automatic switching to an alternative provider, user credential or billing arrangement. Preserve SYS-FR-043; do not add a separate transfer-consent workflow.

```mermaid
flowchart TD
    U["Authenticated user selects authorized connection"] --> S["Subscription-backed: subject to verified feasibility"]
    U --> P["Usage-based API: owner credentials"]
    S --> I["Provider-neutral inference"]
    P --> I
```

The alternatives indicate explicit selection, not automatic fallback.

Memory workload generation and embedding configuration remain independent of conversational selection. Illustrative configuration: conversational inference uses an eligible user's own verified subscription connection, memory generation uses a local model, and embeddings execute locally. Independently authorized remote memory generation remains conditional on required provider compatibility. A provider that silently relies on shared credentials, inherits conversational billing authorization or defaults to remote embeddings is not conforming. Verify applicable configurations and isolation for foreground and background workloads.

#### Dependency failure and external side-effect accountability

Failure of transport or loss of response does not establish that an external operation failed to execute. Classify outcomes based on available evidence rather than assumptions.

| Outcome | Interpretation and Mimir obligation |
|---|---|
| Confirmed success | Sufficient evidence of dependency completion; perform applicable authoritative application finalization. |
| Confirmed failure before execution | Known not to have taken effect; use approved bounded retry only where safe. |
| Confirmed permanent failure | Cannot complete under current conditions; report failure and preserve applicable state/evidence. |
| Partial or interrupted execution | Execution began but did not complete normally; preserve evidence and resolve authoritative state. |
| Ambiguous outcome | Prior external effect not established; reconcile or retain for authorized intervention. |

```mermaid
flowchart TD
    A["Durable ingestion obligation"] --> B["Invoke designated memory provider"]
    B --> C{"Provider outcome"}
    C -->|"Confirmed success"| D["Record resolved processing outcome"]
    C -->|"Known safe transient failure"| E["Approved bounded retry"]
    C -->|"Permanent failure"| F["Record failure / unresolved processing as applicable"]
    C -->|"Ambiguous outcome"| G["Reconciliation required"]
    G --> H{"Safe disposition established?"}
    H -->|"Yes"| I["Apply verified disposition"]
    H -->|"No"| J["Preserve evidence for authorized intervention"]
    E --> B
```

Illustrative outcome classification, not an execution state-machine specification. A provider mutation can occur before an acknowledgement is lost. Durable ingestion coordination accounts for accepted work but does not prove exactly-once external effects. Canonical stale-worker protection prevents stale authoritative commits, not necessarily external effects of already-issued requests. Preserve approved retry limits and no-blind-replay policy. Provider-reported success remains distinct from authoritative Mimir finalization.

| Unavailable dependency | Capability-aware handling |
|---|---|
| Canonical relational persistence | Reject operations requiring unavailable authoritative state; do not claim core readiness. |
| Managed-memory provider | Preserve independently safe capabilities and outstanding obligations; truthful degraded-context behavior. |
| Embedding generation | Suspend affected ingestion or retrieval capabilities. |
| Local conversational model | Disable affected local inference capability. |
| Remote inference service | Report selected connection failure; no automatic substitution. |
| Remote authorization service | Prevent unauthorized execution; preserve independent safe capabilities. |
| Backup destination | Report failed backup; do not represent incomplete artifacts as recoverable. |

Logical capability boundaries do not establish physical failure isolation. Shared runtime/resource failure can affect multiple configured workloads. Security or integrity uncertainty must fail closed as applicable; do not treat it merely as a performance degradation. Detailed error classification, recovery and readiness mechanisms remain downstream.

#### Operational dependency assurances

| Operational/environmental dependency | Required responsibility |
|---|---|
| Schema migration mechanism | Apply authorized ordered changes and validate compatibility. |
| Deployment tooling | Repeat supported installation and service configuration. |
| Software artifact sources | Supply identifiable approved software versions. |
| Model artifact sources | Explicitly provision compatible authorized model resources. |
| Protected backup storage | Retain recovery artifacts with applicable confidentiality/integrity protections. |
| Host environment | Supply supported OS, networking, storage and compute capabilities. |

Migration, provisioning and recovery tooling are not automatically continuously running application services. After provisioning, fully local operation cannot require continued artifact-registry access, remote authentication or telemetry. Retain simple, data-preserving deployment and independently verifiable backend operation. Compatible clients remain external interacting systems, not mandatory backend dependencies. No new cluster orchestration, centralized secrets service, database pooler, broker or monitoring stack is mandated.

#### Coordinated recovery and portability

```mermaid
flowchart TD
    C["Mimir recovery coordination"] --> DB["Canonical persistence"]
    C --> M["Provider-owned memory state"]
    C --> R["Required configuration and recovery metadata"]
    DB --> B["Protected coordinated recovery artifact"]
    M --> B
    R --> B
    B --> V["Validated restoration before ordinary operation"]
```

Conceptual recovery boundary, not a specified backup format. Each persistent dependency must provide supported recoverability through its own mechanism or validated deployment-level mechanism. Mimir coordinates a consistent recovery point, validates backup completeness/integrity and source/target compatibility, preserves confidentiality and applicable owner scope, and establishes valid restored authorization and disposition of outstanding operations before resuming service. Preserve approved on-demand coordinated backup and restoration, stale-session invalidation, provider-connection revalidation and safe restored execution/ingestion reconciliation. No automatic re-execution of effects that may have occurred after the backup recovery point.

Verify the full inventory of provider-owned durable state; do not assume that backing up the vector store alone is sufficient for managed-memory recovery. The chosen provider configuration may require additional records, indexes, metadata or configuration. Enumeration/export is not necessarily complete backup, lossless state migration, recoverable semantic indexing, identity preservation or resolution of outstanding ingestion. Establish each applicable guarantee with evidence.

#### Dependency compatibility and substitution

| Compatibility level | Meaning |
|---|---|
| Contract compatibility | Supports required provider-neutral operations and semantics. |
| Behavioral compatibility | Satisfies applicable ownership, reliability, configuration and quality assurances. |
| State compatibility | Preserves or supports controlled migration of authoritative persistent state where applicable. |

Compatible inference runtimes may differ in resource requirements and hardware support. Contract-compatible memory providers may have different internal persistent representations. Provider-neutral integration is necessary for independent substitution but does not alone establish behavioral, state or operational compatibility. Verify applicable compatibility of approved configurations, versions, upgrades and replacements. Neither arbitrary live provider replacement, automatic state conversion nor unvalidated upgrades are implied by V1 extensibility. Preserve independent inference and memory boundaries without introducing common generic provider abstractions or competing memory authority.

#### Dependency conformance verification

Apply approved Sections 3.1 and 3.9 benchmark, actual-provider invocation, impact/risk-based selection and evidence reuse policies. Distinguish deterministic substitute evidence from actual mechanism evidence. Retain applicable traceable verification and independent review of integration assurances.

| Verification context | Scope |
|---|---|
| Routine development | Deterministic substitutes, capability validation, normalized errors, contract tests and impacted component integration tests. |
| Dependency-impact verification | Targeted actual-dependency tests for relevant configuration, integration behavior, persistence guarantee or version change. |
| Milestone/release verification | Applicable real-provider compatibility, integrated recovery, isolation, supported environment and system acceptance evidence. |

These contexts clarify approved tiered verification rather than impose a competing test taxonomy. Previously collected evidence may be reused only according to approved applicability and integrity policies. Do not silently consume paid or personal subscription capacity in routine verification; invoke applicable actual model workloads deliberately, not continuously or periodically as a synthetic production health workload.

| Illustrative change | Expected affected verification |
|---|---|
| Project metadata validation refactor | Targeted application and applicable persistence tests; no unrelated model execution. |
| Memory provider owner-scope configuration change | Actual managed-memory isolation and compatibility verification. |
| Relational persistence upgrade | Applicable migrations, integrity, concurrency and recovery verification. |
| Inference adapter change | Adapter contracts and targeted actual-provider verification. |
| Embedding model change | Actual representation/index compatibility and applicable migration verification. |
| Backup coordination change | Targeted coordinated backup and restoration tests. |

Examples are not fixed test-selection rules. Select based on actual change impact and risk, escalate on uncertainty, preserve assurance and independence, and avoid unnecessary engineering resource/token consumption. Exact mechanisms, compatibility baselines, versions and acceptance evidence remain downstream.

#### D01-68 — Explicit dependency assurance contracts

**Decision:** Mimir MUST establish explicit required capabilities, guarantees, limitations and applicability conditions for each architecturally significant external dependency.

Dependency-provided guarantees, Mimir-enforced guarantees and verified integration guarantees MUST be distinguishable.

Dependency selection MUST NOT independently establish that the associated system requirements have been satisfied.

**Rationale:** Prevent unsupported assumptions about external technology capabilities.

**Traceability:** D01-44, D01-52, D01-66, SYS-QA-128, SYS-QA-134.

#### D01-69 — Canonical persistence dependency guarantees

**Decision:** The designated canonical relational persistence mechanism MUST provide the durability, transactional, concurrency, integrity, authorization and recoverability capabilities necessary to enforce Mimir's approved canonical information guarantees.

Mimir MUST establish appropriate application transaction boundaries and MUST verify persistence-enforced guarantees under the actual supported access configuration.

**Rationale:** Ensure that canonical information and execution integrity are supported by verified persistence mechanisms.

**Traceability:** D01-53, SYS-QA-055–SYS-QA-071, SYS-QA-077, SYS-QA-127, SYS-CON-014.

#### D01-70 — Managed-memory provider guarantees

**Decision:** The selected managed-memory provider MUST support the approved memory extraction, consolidation, correction, durable persistence, owner-scoped retrieval, browsing and recoverability responsibilities.

Mimir MUST verify applicable ownership and lifecycle guarantees across the managed-memory integration boundary and MUST NOT introduce a competing semantic memory engine to compensate for unresolved provider incompatibility.

**Rationale:** Preserve Mimir's central product capability and independent managed-memory ownership.

**Traceability:** D01-54, D01-62, SYS-FR-063–SYS-FR-081, SYS-QA-065–SYS-QA-066, SYS-QA-078, SYS-QA-128.

#### D01-71 — Embedding and semantic storage compatibility guarantees

**Decision:** The designated embedding and managed-memory storage mechanisms MUST provide compatible representations, persistent retrieval behavior and applicable ownership and recovery guarantees.

Mimir MUST preserve sufficient embedding configuration identity to validate compatibility and MUST prevent incompatible representations from being silently mixed or used for retrieval.

V1 embedding generation MUST remain local.

**Rationale:** Preserve semantic retrieval integrity independently of specific embedding models or storage technologies.

**Traceability:** D01-55, SYS-FR-075, SYS-QA-067, SYS-QA-114.

#### D01-72 — Local inference dependency guarantees

**Decision:** The designated local inference runtime MUST support the required capabilities of its approved local workloads, including applicable model execution, streaming, configuration, cancellation integration, failure reporting and internet-independent operation after provisioning.

Hardware compatibility, acceleration and workload capacity MUST be established through applicable verification rather than assumed from hardware availability.

**Rationale:** Establish genuinely operational local inference without assuming universal runtime or hardware support.

**Traceability:** D01-55, SYS-FR-031–SYS-FR-032, SYS-FR-040, SYS-FR-044–SYS-FR-046, SYS-QA-161, SYS-QA-167.

#### D01-73 — Remote inference and authorization guarantees

**Decision:** Remote inference integrations MUST utilize supported, owner-authorized provider mechanisms and MUST preserve applicable credential, entitlement, data-transfer and workload-selection boundaries.

Provider-specific limitations concerning availability, cancellation, usage reporting and execution outcomes MUST be explicitly represented.

Subscription-backed integration MUST remain subject to verified authorized feasibility.

**Rationale:** Preserve user-owned remote inference and billing control without assuming unsupported provider guarantees.

**Traceability:** D01-56, SYS-FR-033–SYS-FR-047, SYS-FR-102, SYS-CON-004–SYS-CON-005.

#### D01-74 — Dependency failure and side-effect accountability

**Decision:** Mimir MUST establish compatible dependency failure classifications and recovery behavior sufficient to distinguish confirmed outcomes from partial, interrupted or ambiguous external execution.

Mimir MUST preserve unresolved execution evidence and MUST NOT assume exactly-once external execution or automatically replay potentially duplicated side effects.

Dependency failure MUST be contained according to approved capability-aware degradation policies.

**Rationale:** Prevent unsafe retry, duplicate provider effects and misleading application outcomes.

**Traceability:** D01-58, D01-66, SYS-FR-046, SYS-FR-070, SYS-FR-096–SYS-FR-100, SYS-QA-049–SYS-QA-050, SYS-CON-017.

#### D01-75 — Operational dependency guarantees

**Decision:** Selected deployment, migration, provisioning and operational dependencies MUST support repeatable, compatible and data-preserving deployment lifecycle operations.

Mimir MUST distinguish operational dependencies from continuously required runtime dependencies and MUST NOT introduce unnecessary runtime infrastructure solely to support occasional operational activities.

**Rationale:** Preserve proportionate, maintainable single-host deployment.

**Traceability:** D01-57, D01-59, D01-65, SYS-FR-138–SYS-FR-145, SYS-QA-163–SYS-QA-172.

#### D01-76 — Coordinated dependency recoverability

**Decision:** Persistent dependencies MUST support validated recovery mechanisms sufficient to preserve required canonical and provider-managed state.

Mimir MUST coordinate recovery across those dependency boundaries and MUST verify completeness, integrity, compatibility, authorization and outstanding execution obligations before restored operation resumes.

Dependency export capability MUST NOT independently be considered evidence of complete recoverability.

**Rationale:** Preserve the recoverability of the integrated system rather than isolated storage mechanisms alone.

**Traceability:** SYS-FR-081, SYS-FR-130–SYS-FR-137, SYS-QA-052, SYS-QA-069, SYS-QA-169, SYS-CON-019.

#### D01-77 — Controlled dependency compatibility and substitution

**Decision:** Mimir MUST evaluate selected and replacement dependencies against applicable contract, behavioral and persistent-state compatibility requirements.

Dependency upgrades and substitutions MUST preserve approved integration boundaries and MUST NOT invalidate required information, security, recovery or execution guarantees.

Unverified compatibility MUST NOT be represented as supported compatibility.

**Rationale:** Enable controlled technological evolution without compromising authoritative application behavior.

**Traceability:** D01-23, SYS-QA-102, SYS-QA-108–SYS-QA-114, SYS-QA-121, SYS-CON-008.

#### D01-78 — Evidence-based dependency conformance verification

**Decision:** Mimir MUST establish traceable evidence that selected external dependencies and their integrations satisfy allocated system requirements.

Actual dependency verification MUST be performed where deterministic substitutes cannot establish the required guarantees.

Dependency verification MUST follow the approved impact-based, risk-based and tiered verification strategy, including controlled evidence reuse and selective invocation of actual model workloads.

**Rationale:** Maintain architectural assurance while avoiding unnecessary testing, infrastructure consumption and agentic development token usage.

**Traceability:** SYS-QA-127–SYS-QA-140, SYS-CON-023, D01-36.

#### 4.5 downstream decisions and closure

All eleven decisions D01-68–D01-78 are owner-approved without additional considerations. The approved dependency responsibilities establish criteria for technology assessment, integration design and verification, not actual compatibility results, final versions, interfaces or implementation authorization.

Host and environmental prerequisites remain for Section 4.6; internal integration responsibility allocation for Section 5; provider-neutral interfaces and failure mechanisms for Section 6; information representations for Section 7; dependency trust, credential and authorization enforcement for Section 8; specific technology selection and assurance/compatibility register for Section 9; physical deployment and resource placement for Section 10; detailed operational/recovery procedures for Section 11; evolution for Section 12; and formal conformance and acceptance evidence for Section 13 and the backend SDD.

Proceed to Section 4.6 — Environmental assumptions, establishing the operating-environment prerequisites, assumptions and validation boundaries necessary to realize approved V1 capabilities without prematurely committing to unverified specific hardware/platform compatibility or detailed deployment mechanisms.

### 4.6 Environmental assumptions

**Status:** Approved (D01-79–D01-89; owner review 2026-12-27). Environmental assumption classification, platform boundaries, resource sufficiency, acceleration and placement, workload prerequisites, private networking, host trust, storage and recovery, time and interruption assumptions, provisioning and capability-aware validation are approved. Actual supported configurations, resource budgets, detailed mechanisms and acceptance evidence remain downstream.

#### Purpose and reconciliation

Sections 4.1–4.5 establish the system's context, actors, external dependencies, responsibility boundaries and dependency assurances. This section identifies the environmental conditions upon which the fulfillment of those responsibilities depends. Distinguish an operating-environment assumption from a guarantee provided by Mimir or its dependencies. For example, canonical restart durability depends on compatible durable storage; first-class local inference does not imply that every host can execute every model.

Reconcile the original `backend/OPERATIONS.md`, `backend/ARCHITECTURE.md`, `docs/decisions/FINAL_V1.md`, `THREAT_MODEL.md` and future OpenVINO architecture appendix with approved Sections 1–3 and 4.1–4.5.

| Original design assumption | Revised V1 direction |
|---|---|
| Single-host deployment | Retained. |
| Linux and macOS | Candidate deployment platforms subject to actual compatibility verification. |
| Local-only inference | Revised to first-class local and remote inference. |
| Docker Compose deployment | Retained as preferred deployment candidate. |
| Containerized Ollama with host-native alternative | Platform-appropriate runtime placement. |
| CPU/GPU detection | Distinguish detection from actual acceleration and workload compatibility. |
| Local embedding generation | Retained. |
| Private infrastructure networking and loopback-only client access | Retained. |
| Encrypted host storage and backups | Retain approved at-rest protection and encrypted backup requirements. |
| Manual, coordinated recovery | Retained, excluding deferred destructive lifecycle workflows. |
| Explicit installation and model provisioning | Retained and extended to independent workload profiles. |
| Continuous availability of local dependencies | Capability-aware readiness and failure containment. |

Preserve local-first architecture without requiring large local conversational inference resources for every installation. Technology names are reconciliation inputs, not new selections or established compatibility.

#### Environmental assumption classification

| Classification | Meaning | Example |
|---|---|---|
| Mandatory prerequisite | Required for safe operation of the applicable system capability. | Compatible durable local storage. |
| Conditional prerequisite | Required only for an enabled workload or operational activity. | Internet connectivity for selected remote inference. |
| Verified environmental capability | Requires supporting evidence rather than inference from host inventory. | Actual accelerator use. |
| Environmental trust assumption | Condition supporting security or operational guarantees. | Sufficiently trustworthy host operating system. |

Absent prerequisites have different effects on core readiness and independent capabilities. For example, absence of a compatible GPU need not prevent remote inference, local embeddings or canonical information access where independently operable; unsafe/unavailable canonical persistence prevents operations requiring authoritative state. Preserve D01-58, D01-68 and approved capability-aware degradation and fail-closed policies.

#### Single-host environment and availability

```mermaid
flowchart TD
    subgraph H["Single deployment host"]
        C["Independent compatible local client"] -->|"Loopback, authenticated"| B["Mimir backend"]
        B --> DB["Canonical persistence"]
        B --> M["Managed-memory provider and associated storage"]
        B --> L["Local model runtime"]
        M -.->|"Applicable local workloads"| L
    end
    B -->|"Conditional owner-authorized outbound access"| R["Remote inference services"]
    M -.->|"Conditional authorized memory generation"| R
```

Conceptual environmental boundary, not physical topology or exhaustive integration graph. Supporting infrastructure communications remain private. Remote inference does not transform the locally hosted canonical application deployment into a distributed deployment. Multi-host application/storage coordination, cluster orchestration, redundant instances, automatic failover and distributed workload scheduling remain outside V1.

Personal hosting may involve shutdown, suspension/hibernation, resource contention, interrupted connectivity and local runtime stops. Do not assume exclusive host access or a continuously available dedicated server. Preserve applicable durable state and recover when the environment becomes available. Active generation need not be resumable across host suspension/restart; apply approved interruption, stale-authority, ambiguity and reconciliation requirements. The eventual dedicated self-hosted machine is a candidate environment, not a V1 prerequisite.

#### Host platforms and execution environments

| Environment | Disposition |
|---|---|
| Linux x86-64 | Primary candidate for initial implementation and reference verification. |
| macOS on Apple Silicon | Intended candidate for future dedicated self-hosting. |
| Windows Subsystem for Linux | Candidate development and verification environment; deployment support requires separate evidence. |
| Native Windows | Deferred. |
| Cloud-hosted Linux | Future deployment direction, not independently supported V1 deployment environment. |

These are candidate directions and exclusions, not a verified supported matrix. Section 10.1 establishes approved OS/architecture/runtime/dependency/workload combinations and limitations using actual compatibility evidence.

| Platform-independent application guarantees | Environment-specific realization |
|---|---|
| Conversation management and canonical history | Runtime placement and OS integration |
| Authentication, ownership and user isolation | Host protection facilities and configuration |
| Canonical execution lifecycle | Hardware acceleration, available resources and model/runtime capabilities |
| Managed-memory ownership | Supported dependency configurations |
| Client contracts and persistence guarantees | Deployment paths, packaging and resource performance |

Host inventory does not prove access within a VM, container or other execution environment. Validate actual device exposure, filesystem semantics, connectivity and environmental prerequisites within the applicable configuration. Do not infer platform support from development use, successful builds or another platform's dependency behavior. Differences in infrastructure realization, model output and performance do not authorize changes to approved canonical application semantics.

#### Computational resources and contention

Establish resource sufficiency by workload profile rather than an unverified universal V1 minimum.

| Resource | Illustrative consumers |
|---|---|
| CPU | Backend processing, persistence, memory processing and local model execution where applicable. |
| System memory | Backend, supporting dependencies, loaded models and execution state. |
| Accelerator memory | Accelerated local workloads. |
| Persistent storage | Canonical data, managed memories, indexes, model resources and operational information. |
| Storage throughput | Persistence, model loading and indexing. |
| Network capacity | Selected remote workloads, provisioning and applicable recovery transfers. |

```mermaid
flowchart TD
    C["Conversational generation"] --> H["Shared host resources"]
    M["Memory generation"] --> H
    E["Embedding generation"] --> H
    H --> CPU["CPU"]
    H --> RAM["System memory"]
    H --> GPU["Accelerator resources"]
    H --> IO["Storage I/O"]
```

Independent workloads may share physical resources, including resources consumed by other host applications. Actual available capacity may vary. Preserve bounded admission, concurrency, memory, connections and transient queues; insufficient capacity requires controlled outcomes without discarding durable state or unresolved obligations. Characterize applicable idle, remote/local interactive, background and mixed workloads, model initialization/residency, increasing data volume and resource contention under the selective benchmark policy of Sections 3.1–3.3 and 3.9. No numerical system minimum, universal accelerator requirement or performance target is established here.

#### Verified acceleration and runtime placement

Hardware presence is distinct from verified model-runtime execution. The following are separate assessment steps:

1. Identify applicable hardware inventory.
2. Validate compatible OS, driver and runtime configuration.
3. Verify access within the actual host/container/virtualized execution environment.
4. Validate selected model/configuration/representation and resource fit.
5. Demonstrate actual execution, applicable accelerator use and observed resource/performance characteristics.

Candidate scenarios include existing Linux desktop hardware with limited dedicated accelerator memory, Intel Core Ultra laptop configurations with shared-memory considerations, future Apple Silicon self-hosting and CPU-only environments. These are assessment inputs, not hardware/model compatibility claims. No NPU support, specific driver/runtime or universal acceleration requirement is assumed.

```mermaid
flowchart TD
    subgraph A["Candidate containerized local runtime"]
        subgraph AC["Container deployment"]
            AB["Mimir backend"] --> AR["Local model runtime"]
        end
        AR --> AH["Host hardware resources"]
    end
    subgraph B["Candidate host-native local runtime"]
        subgraph BC["Container deployment"]
            BB["Mimir backend"]
        end
        BB --> BR["Host-native local model runtime"]
        BR --> BH["Host hardware resources"]
    end
```

Illustrative placement alternatives, not a prescribed physical topology. Both preserve the provider-neutral application boundary, private communications and loopback-only client ingress. Host-native placement may be appropriate where verified platform/runtime behavior supports it; not every dependency must be containerized. Actual installation, placement, device access and compatibility remain for Sections 9–10. Do not introduce a general-purpose application hardware scheduler.

#### Workload-specific environment profiles

Retain the illustrative profiles from SYS-QA-162. These configurations do not exhaust the independently configurable workload combinations.

| Workload | A: Hybrid assistant | B: Remote generation | C: Fully local assistant |
|---|---|---|---|
| Conversational inference | Remote | Remote | Local |
| Managed-memory generation | Local | Remote, conditionally compatible and independently authorized | Local |
| Embedding generation | Local | Local | Local |

| Environmental prerequisite | A | B | C |
|---|---|---|---|
| Canonical persistence | Required | Required | Required |
| Managed-memory infrastructure | Required | Required | Required |
| Local embedding model | Required | Required | Required |
| Local memory-generation model | Required | Not required for selected workload | Required |
| Local conversational model | Not required for selected workload | Not required for selected workload | Required |
| Remote conversational authorization | Required | Required | Not required |
| Remote memory-generation authorization | Not required | Required | Not required |
| Internet connectivity for configured generation | Required | Required | Not required after provisioning |

Profile A remains a candidate initial configuration for limited local hardware; Profile B requires verified remote memory-generation compatibility and separate owner authorization; Profile C must be genuinely operational and verified on suitable supported hardware. No profile authorizes silent fallback, remote embeddings or mandatory provisioning of unnecessary large local models.

Individual users can select supported configurations subject to applicable deployment policy. Account for combined workload demands while preserving independent authorization, credentials, billing and local-only privacy. A remote connection configured for one user, or enabled elsewhere in a deployment, does not authorize its use for another user or a local-only workload.

#### Network and conditional connectivity

| Inbound or local communication | V1 assumption |
|---|---|
| Compatible local client to Mimir | Loopback-only canonical authenticated interface. |
| Mimir to local dependencies | Designated private communications. |
| LAN or Internet client to Mimir | Excluded. |
| Publicly exposed persistence or supporting infrastructure | Prohibited. |

Trust in a home LAN does not authorize broader V1 ingress. Platform-dependent container/host connectivity remains downstream and must preserve approved boundaries.

| Activity | External connectivity requirement |
|---|---|
| Application authentication and canonical history | Not required. |
| Fully local generation, memory processing and retrieval | Not required after provisioning. |
| Selected remote inference and applicable authorization maintenance | Required for the selected owner-authorized service. |
| Software/model acquisition | Conditional during explicit provisioning or authorized updates. |
| Local operational inspection | Not required. |

For selected remote workloads, support applicable endpoint resolution, authenticated secure transport and certificate validation. DNS/transport/authorization failures must not weaken protections or authorize automatic fallback. Fully local operation includes supporting memory, embeddings, application authentication and ordinary inspection; it must not depend on remote execution, required external telemetry or continuous external service checks. Verify through a deliberately invoked disconnected-operation scenario. V1 does not require a fully air-gapped installation distribution.

#### Trusted host and environmental protection facilities

V1 assumes a sufficiently trustworthy operating system and authorized host operator. This does not establish unrestricted trust in application requests, clients, provider output or ordinary application administrators. A compromised OS or malicious host operator with unrestricted privileged access is outside the approved comprehensive protection guarantee; this assumption does not remove user isolation, least privilege or restricted application authority.

```mermaid
flowchart TD
    subgraph H["Trusted host administrative context"]
        O["Authorized host operator and environmental protections"]
        subgraph APP["Mimir application authorization boundary"]
            A["Authentication and resource authorization"]
            A --> U1["User A private resources"]
            A --> U2["User B private resources"]
        end
        O -.->|"Restricted deployment integration"| A
    end
```

Conceptual trust relationship; not a detailed threat model or grant of unrestricted application data access. Preserve D01-48 and approved actor boundaries. The environment supports authorized configuration, applicable platform/dependency security management, protected persistence and appropriately restricted host/infrastructure permissions.

Provide suitable environmental protection facilities for deployment secrets, user-owned provider credentials, canonical information, managed-memory state, retained execution information and backup/recovery material. Approved operational at-rest protection remains mandatory; exact encryption, key management, OS permissions and compatible credential storage mechanisms remain for Sections 8–10. Keep deployment-owned and user-owned secrets distinct; cryptographic protection cannot depend on equally accessible co-located decryption material. No enterprise secrets platform is mandated.

#### Persistent storage and recovery environment

| Resource | Environmental expectation |
|---|---|
| Canonical application information | Durable and protected, independent of replaceable software/process state. |
| Provider-managed memory | Durable and protected according to provider compatibility and recovery requirements. |
| Required recovery metadata | Durable and protected. |
| Deployment configuration | Reproducible and appropriately protected. |
| Model resources | Retained or reproducibly provisionable. |
| Software artifacts | Replaceable without destruction of durable user information. |

Actual storage mechanisms must be compatible with selected persistence guarantees. Disposable container state must not be the sole storage for required durable information. Account for accumulating canonical history and managed memories, indexes, model artifacts, bounded operational state, temporary maintenance/recovery space and coordinated backup capacity. Report relevant limitations and safely handle exhaustion without deleting canonical history, user-owned memories or unresolved obligations. Numerical capacity requirements and actual storage topology remain downstream.

Provide suitable protected recovery storage for on-demand coordinated backup. A valid backup on the same physical medium may protect against some application/installation failures but not necessarily failure or destruction of that medium. Distinguish validated restoration of application state from protection against loss of the host/storage environment. Separate protected recovery storage is preferable where practical; no mandatory cloud backup service, distributed recovery infrastructure or automatic scheduling is established. Preserve encrypted backup requirements and protected recovery material, completeness/compatibility checks, restored authorization and outstanding-work reconciliation.

#### Environmental time and process lifecycle

| Application concern | Time dependency |
|---|---|
| Authentication sessions | Expiry and renewal. |
| Execution coordination | Claim expiry and recovery eligibility. |
| Retries | Bounded retry delays. |
| Operational data lifecycle | Applicable retention periods. |
| Diagnostics | Event correlation. |
| Benchmarks and execution observation | Elapsed duration. |

Distinguish calendar time for persistent timestamps, expiry and retention from elapsed-time measurement for durations, local timeouts and benchmarks. The environment must supply sufficiently reliable time for applicable guarantees. Use appropriate monotonic elapsed-time mechanisms where applicable, consistent with Section 3.1. Persistent expiry and recovery state must remain meaningful across process interruptions; do not infer durable cross-restart ordering from process-local elapsed clocks. Known time or authority uncertainty cannot authorize unsafe session renewal, conflicting state transitions or stale claims. Exact tolerances, time sources and handling remain detailed design concerns. Fully local operation must not require a continuously reachable external time-synchronization service.

| Environmental event | Applicable recovery responsibility |
|---|---|
| Controlled service restart | Preserve durable state and applicable obligations. |
| Operating-system restart | Re-establish safe state. |
| Host suspension/hibernation | Reassess applicable execution authority and availability. |
| Unexpected process termination | Apply interrupted-execution and reconciliation policies. |
| Host power loss | Recover within supported persistence/backup guarantees. |

This does not promise uninterrupted generation during suspension, recovery from physically destroyed storage, an always-on machine or mandatory uninterruptible power supply. Preserve approved durable recovery, no blind replay and stale-worker protection; provider effects may already have occurred.

#### Environmental provisioning and readiness validation

| Environmental state | Meaning |
|---|---|
| Provisioned | Applicable software, dependency configuration and selected model resources installed/provided. |
| Available | Relevant components and resources currently accessible and operational. |
| Verified | Evidence establishes that the specified configuration meets applicable requirements. |

Installation or reachability alone is not compatibility evidence. Establish controlled provisioning, portable deployment definitions, validated environment-specific configuration, and protected secret provisioning. Missing/incompatible prerequisites cannot be silently repaired by model substitution, unauthorized external acquisition or weakened security.

| Lifecycle phase | Applicable validation |
|---|---|
| Initial installation | Platform, required resources, dependencies and deployment configuration. |
| Model provisioning | Applicable identity, availability and compatibility. |
| Startup | Required configuration, persistence compatibility and applicable readiness. |
| Configuration/dependency changes | Revalidate affected prerequisites. |
| Ordinary operation | Bounded operational checks and observation of actual resource availability. |
| Explicit compatibility assessment | Selected actual workload/hardware verification. |
| Restoration/migration | Validate target compatibility, authorization and recovery integrity. |

Startup checks and ordinary observations are distinct from benchmark characterization and actual model compatibility verification. Apply impact/risk-based selective invocation and evidence reuse. No mandatory full benchmark at startup, continuous synthetic model generation or routine consumption of personal subscription/paid usage.

| Example detected condition | Expected outcome |
|---|---|
| Incompatible canonical schema | Prevent unsafe core operation. |
| Missing local conversational model | Report affected local inference unavailability. |
| Missing embedding model | Suspend affected memory operations. |
| Insufficient capacity for safe persistence | Reject affected writes safely. |
| Unavailable remote provider connection | Report affected capability; no unauthorized fallback. |
| Unsafe deployment configuration | Prevent affected unsafe operation. |
| Unverified platform | Do not represent as supported. |

Continue independent safe capabilities where possible. Fail closed where ownership, security or canonical integrity cannot be established. Relevant environment changes may invalidate earlier compatibility evidence; preserve approved conformance and change-control obligations.

#### D01-79 — Explicit environmental assumption classification

**Decision:** Mimir MUST identify applicable environmental assumptions and distinguish mandatory prerequisites, conditional prerequisites, verified environmental capabilities and environmental trust assumptions.

Environmental assumptions MUST NOT be represented as established guarantees without applicable verification or explicit qualification.

**Rationale:** Make environmental dependencies and limitations explicit before detailed architecture and deployment design.

**Traceability:** D01-57, D01-65, D01-68, SYS-FR-139, SYS-QA-158.

#### D01-80 — Supported host platform boundaries

**Decision:** Mimir MUST establish an explicit supported operating-environment boundary covering applicable host platforms, processor architectures, execution environments and relevant dependency configurations.

Supported platform differences MUST NOT change approved canonical application behavior or security and information-integrity guarantees.

Unsupported or unverified environments MUST NOT be represented as supported.

**Rationale:** Preserve credible portability without assuming universal operating-system or hardware compatibility.

**Traceability:** SYS-QA-158–SYS-QA-160, SYS-QA-164, SYS-QA-174.

#### D01-81 — Single-host resource sufficiency and contention

**Decision:** V1 MUST assume a single-host deployment with finite computational, storage and communication resources.

Mimir MUST establish workload-specific resource prerequisites and account for shared-resource contention.

Resource sufficiency and supported workload capacity MUST be established through approved characterization rather than assumed from host specifications alone.

**Rationale:** Preserve proportionate deployment and realistic resource expectations across existing and future hosting environments.

**Traceability:** SYS-QA-013–SYS-QA-025, SYS-QA-026–SYS-QA-027, SYS-CON-002, SYS-CON-018.

#### D01-82 — Verified acceleration and platform-appropriate runtime placement

**Decision:** Mimir MUST distinguish detected hardware capabilities from verified model-runtime execution capabilities.

Local inference placement MUST accommodate supported host-native or containerized configurations where applicable while preserving approved application and security boundaries.

Specific accelerator support MUST NOT be assumed without applicable execution evidence.

**Rationale:** Enable suitable local model execution without imposing a universal hardware or runtime requirement.

**Traceability:** D01-72, SYS-QA-160–SYS-QA-161.

#### D01-83 — Workload-specific environmental prerequisites

**Decision:** Environmental prerequisites MUST be determined independently for configured conversational inference, managed-memory generation and embedding workloads.

A deployment MUST NOT require unnecessary local model resources for workloads configured for remote execution.

The fully local operating profile MUST remain operational without remote authorization or external inference connectivity after required local resources have been provisioned.

**Rationale:** Support current hardware limitations without compromising first-class local inference or future self-hosting objectives.

**Traceability:** SYS-FR-031–SYS-FR-032, SYS-FR-042, SYS-FR-075, SYS-QA-162, SYS-QA-166–SYS-QA-167, SYS-CON-004.

#### D01-84 — Private network and conditional external connectivity

**Decision:** V1 MUST assume an operating environment capable of enforcing loopback-only client ingress and approved private infrastructure communications.

External connectivity MUST be treated as a conditional prerequisite for authorized remote workloads and applicable provisioning or operational activities.

Unavailable external connectivity MUST NOT introduce unauthorized provider fallback or weaken approved communication protections.

**Rationale:** Preserve local-first operation and secure connectivity independently of remote provider availability.

**Traceability:** D01-56, D01-73, SYS-QA-043, SYS-QA-073, SYS-QA-082–SYS-QA-083, SYS-CON-003–SYS-CON-005.

#### D01-85 — Trusted host and protected environmental facilities

**Decision:** Mimir V1 MUST establish explicit trust assumptions regarding the host operating system, authorized host administration and environmental facilities used to protect persistent information and secrets.

Environmental trust MUST NOT replace application-level authorization, least privilege or user isolation.

Supported operational deployments MUST provide the environmental protections required by the approved security architecture.

**Rationale:** Distinguish environmental security prerequisites from guarantees enforced by Mimir itself.

**Traceability:** D01-48, D01-65, SYS-QA-072, SYS-QA-077–SYS-QA-081, SYS-QA-087, SYS-CON-006–SYS-CON-007.

#### D01-86 — Durable storage and protected recovery prerequisites

**Decision:** The operating environment MUST provide durable, compatible and appropriately protected storage for required authoritative information and recovery resources.

Mimir MUST account for storage capacity and applicable recovery prerequisites without depending on destructive removal of canonical user information.

Recovery guarantees MUST distinguish validated application-state recovery from protection against failure or loss of the underlying hosting environment.

**Rationale:** Preserve durable information and realistic recovery expectations under non-destructive V1 lifecycle constraints.

**Traceability:** D01-76, SYS-FR-130–SYS-FR-135, SYS-QA-022, SYS-QA-052, SYS-QA-068–SYS-QA-069, SYS-QA-168, SYS-CON-019.

#### D01-87 — Environmental time and interruption assumptions

**Decision:** Mimir MUST establish environmental timekeeping and process-lifecycle assumptions consistent with approved authentication, execution coordination, retention and recovery guarantees.

The architecture MUST distinguish persistent calendar-time semantics from applicable elapsed-duration measurement and MUST account for unexpected process interruption, host suspension and restart.

Known environmental time or execution-authority uncertainty MUST NOT authorize unsafe state transitions or stale execution claims.

**Rationale:** Preserve reliable authorization, execution coordination and recovery on personal computing environments that may not be continuously available.

**Traceability:** SYS-FR-007–SYS-FR-009, SYS-FR-096–SYS-FR-100, SYS-FR-103, SYS-QA-001, SYS-QA-040, SYS-QA-048, SYS-QA-051.

#### D01-88 — Controlled environmental provisioning and configuration

**Decision:** Mimir MUST establish explicit and controlled provisioning prerequisites for required software, dependencies, selected model resources, configuration and protected credentials.

Portable deployment definitions MUST remain distinguishable from environment-specific configuration and protected secret material.

Missing or incompatible prerequisites MUST NOT be silently resolved through unauthorized model substitution, external downloads or weakened security configuration.

**Rationale:** Ensure predictable, reproducible installation and operation.

**Traceability:** D01-75, SYS-FR-138–SYS-FR-144, SYS-QA-163–SYS-QA-166, SYS-QA-171.

#### D01-89 — Environmental validation and capability-aware readiness

**Decision:** Mimir MUST validate applicable environmental prerequisites during supported installation, startup and relevant configuration or lifecycle changes.

Provisioning success, current availability and verified compatibility MUST remain distinguishable.

Detected environmental incompatibility or resource unavailability MUST result in safe, actionable outcomes and approved capability-aware degradation, without introducing mandatory continuous synthetic workload verification.

**Rationale:** Preserve reliable operational readiness without unnecessary infrastructure, verification time or model consumption.

**Traceability:** SYS-FR-139, SYS-FR-149–SYS-FR-150, SYS-QA-041–SYS-QA-046, SYS-QA-137, SYS-QA-164, SYS-QA-174.

#### 4.6 downstream decisions and Section 4 closure

All eleven decisions D01-79–D01-89 are owner-approved without additional considerations. Section 4 is complete at the system-context, actor, external-dependency, ownership, assurance and environmental-assumption level (D01-39–D01-89). The decisions establish architectural boundaries and prerequisites, not verified hardware configurations, final technology selections, quantitative resource budgets, detailed mechanisms or implementation authorization. Linux x86-64 remains a primary candidate reference environment, not a demonstrated support claim.

Internal allocation of resource and integration responsibilities remains for Section 5; environment-dependent communications for Section 6; persistent information and storage representation for Section 7; detailed trust and protection mechanisms for Section 8; runtime/model technology selection for Section 9; verified supported environment matrix, topology, storage placement, numerical resource allocation, acceleration, configuration and deployment lifecycle for Section 10; detailed operational procedures and recovery for Section 11; evolution for Section 12; compatibility and acceptance evidence for Section 13 and the backend SDD.

Proceed to Section 5.1 — System architectural strategy. Evaluate and justify a proportionate modular architectural approach for V1 consistent with the approved requirements, quality drivers, constraints, Single Responsibility Principle, independent provider boundaries, canonical ownership, execution semantics, operational simplicity and agent-oriented architectural enforcement. Reserve formal subsystem inventory, individual responsibilities, dependency relationships and detailed component design for their designated subsequent sections and backend SDD.

## 5. System Decomposition and Architectural Strategy

**Status:** Composed for coherent owner baseline review; already approved source policies retain their status. See [Section 5 architecture module](composition/shared/structure.md).

*Section responsibility (authoring guidance, not normative design):* Establish system-level organization and structural constraints without prematurely designing internal software components. Distinguish a logical subsystem from an independently deployable unit and from a software component.

### 5.1 System architectural strategy

See the [composed architecture for Section 5.1](composition/shared/structure.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 5.2 Logical subsystem inventory

See the [composed architecture for Section 5.2](composition/shared/structure.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 5.3 Subsystem responsibilities

See the [composed architecture for Section 5.3](composition/shared/structure.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 5.4 Responsibility ownership and boundaries

See the [composed architecture for Section 5.4](composition/shared/structure.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 5.5 Inter-subsystem dependency relationships

See the [composed architecture for Section 5.5](composition/shared/structure.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 5.6 System-level architectural patterns

See the [composed architecture for Section 5.6](composition/shared/structure.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 5.7 Architectural invariants

See the [composed architecture for Section 5.7](composition/shared/structure.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

## 6. Integration and Communication Architecture

**Status:** Composed for coherent owner baseline review; already approved source policies retain their status. See [Section 6 architecture module](composition/shared/integration.md).

*Section responsibility (authoring guidance, not normative design):* Specify system interface boundaries, integration strategy and communication requirements. Detailed operation contracts and schemas belong to their assigned downstream specifications.

### 6.1 Integration principles

See the [composed architecture for Section 6.1](composition/shared/integration.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 6.2 System interface inventory

See the [composed architecture for Section 6.2](composition/shared/integration.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 6.3 Communication protocols

See the [composed architecture for Section 6.3](composition/shared/integration.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 6.4 Synchronous communication

See the [composed architecture for Section 6.4](composition/shared/integration.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 6.5 Asynchronous communication

See the [composed architecture for Section 6.5](composition/shared/integration.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 6.6 Streaming communication

See the [composed architecture for Section 6.6](composition/shared/integration.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 6.7 Interface ownership

See the [composed architecture for Section 6.7](composition/shared/integration.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 6.8 Compatibility and versioning

See the [composed architecture for Section 6.8](composition/shared/integration.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 6.9 Integration failure boundaries

See the [composed architecture for Section 6.9](composition/shared/integration.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

## 7. Data and Information Architecture

**Status:** Composed for coherent owner baseline review; already approved source policies retain their status. See [Section 7 architecture module](composition/shared/data.md).

*Section responsibility (authoring guidance, not normative design):* Define system-level information ownership, authority and lifecycle, distinct from database schemas and software-level persistence design.

### 7.1 Information domains

See the [composed architecture for Section 7.1](composition/shared/data.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 7.2 Authoritative data ownership

See the [composed architecture for Section 7.2](composition/shared/data.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 7.3 Sources of truth

See the [composed architecture for Section 7.3](composition/shared/data.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 7.4 Data persistence strategy

See the [composed architecture for Section 7.4](composition/shared/data.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 7.5 Information flow

See the [composed architecture for Section 7.5](composition/shared/data.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 7.6 Derived and replicated data

See the [composed architecture for Section 7.6](composition/shared/data.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 7.7 Consistency and integrity requirements

See the [composed architecture for Section 7.7](composition/shared/data.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 7.8 Data lifecycle

See the [composed architecture for Section 7.8](composition/shared/data.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 7.9 Data portability

See the [composed architecture for Section 7.9](composition/shared/data.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

## 8. Security and Trust Architecture

**Status:** Composed for coherent owner baseline review; already approved source policies retain their status. See [Section 8 architecture module](composition/shared/security.md).

*Section responsibility (authoring guidance, not normative design):* Define security objectives, trust boundaries and protection obligations. Mechanisms are specified in the applicable outcome design artifacts.

### 8.1 Security objectives

See the [composed architecture for Section 8.1](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 8.2 Trust boundaries

See the [composed architecture for Section 8.2](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 8.3 Threat model

See the [composed architecture for Section 8.3](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 8.4 Identity and authentication strategy

See the [composed architecture for Section 8.4](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 8.5 Authorization strategy

See the [composed architecture for Section 8.5](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 8.6 User and tenant isolation

See the [composed architecture for Section 8.6](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 8.7 Data protection

See the [composed architecture for Section 8.7](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 8.8 Secrets and credential management

See the [composed architecture for Section 8.8](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 8.9 External dependency trust

See the [composed architecture for Section 8.9](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 8.10 AI-specific security concerns

See the [composed architecture for Section 8.10](composition/shared/security.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

## 9. Technology Architecture

**Status:** Composed for coherent owner baseline review; already approved source policies retain their status. See [Section 9 architecture module](composition/shared/technology.md).

*Section responsibility (authoring guidance, not normative design):* Establish approved technology selections and explain their fit to the requirements and architecture. Use the technology decision convention in Section 0.

### 9.1 Technology selection principles

Apply the approved provider-replacement and infrastructure-simplicity constraints in [Section 1.5](#15-system-scope) (D01-23–D01-24). Technology selections MUST distinguish V1 deliverables and later-version candidates, including required capabilities, feasibility evidence and acceptable replacement boundaries. No deferred technology becomes required in V1 solely because it is a possible future choice.

See the [composed architecture for Section 9.1](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.2 Programming languages and runtimes

See the [composed architecture for Section 9.2](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.3 Application frameworks

See the [composed architecture for Section 9.3](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.4 Relational persistence technologies

See the [composed architecture for Section 9.4](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.5 Vector and retrieval technologies

See the [composed architecture for Section 9.5](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.6 Managed-memory technologies

See the [composed architecture for Section 9.6](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.7 Model inference technologies

See the [composed architecture for Section 9.7](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.8 Embedding technologies

See the [composed architecture for Section 9.8](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.9 Container and deployment technologies

See the [composed architecture for Section 9.9](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.10 Dependency and version compatibility

See the [composed architecture for Section 9.10](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.11 Technology lifecycle and replacement

D01-23 requires independently replaceable inference and managed-memory providers, including the possibility of a later Mimir-owned implementation. Establish the provider-neutral contracts, compatibility and controlled migration/portability obligations here and in Section 12; do not presume that every provider is interchangeable without validated data migration or capability adaptation.

See the [composed architecture for Section 9.11](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 9.12 V1 technology deliverables and potential later-version extensions

**Approved authoring requirement (D01-24):** For each significant technology concern, distinguish what must be delivered and validated in V1, the boundary that preserves later evolution, and potential extensions that are explicitly outside V1. Candidate future technologies are informational and do not authorize infrastructure, code or migration work.

| Concern | V1 deliverable/selection | Evidence and constraints | Replacement/evolution boundary | Potential later extension (non-normative) |
|---|---|---|---|---|
| Model inference, memory, storage, deployment and other significant technology concerns | See composed technology roles | Evidence explicitly tracked in the module | Independently replaceable provider boundaries and controlled migration | Evaluate only if justified by future requirements |

See the [composed architecture for Section 9.12](composition/shared/technology.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

## 10. Deployment Architecture

**Status:** Composed for coherent owner baseline review; already approved source policies retain their status. See [Section 10 architecture module](composition/shared/deployment.md).

*Section responsibility (authoring guidance, not normative design):* Define physical deployment topology, runtime resources and environment boundaries, separate from concrete deployment configuration.

### 10.1 Supported deployment environments

See the [composed architecture for Section 10.1](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 10.2 Deployment topology

D01-24 requires a simple single-host V1 deployment; distributed orchestration and Kubernetes are excluded. D01-22 restricts client-facing inbound access to loopback. The exact topology and packaging remain pending; remote inference does not require public inbound exposure.

See the [composed architecture for Section 10.2](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 10.3 Deployable unit inventory

See the [composed architecture for Section 10.3](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 10.4 Network topology

See the [composed architecture for Section 10.4](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 10.5 Persistent storage topology

See the [composed architecture for Section 10.5](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 10.6 Resource allocation

See the [composed architecture for Section 10.6](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 10.7 Hardware acceleration

See the [composed architecture for Section 10.7](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 10.8 Environment configuration

See the [composed architecture for Section 10.8](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 10.9 Deployment isolation

See the [composed architecture for Section 10.9](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 10.10 Deployment lifecycle

See the [composed architecture for Section 10.10](composition/shared/deployment.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

## 11. Operational Resilience and Lifecycle

**Status:** Composed for coherent owner baseline review; already approved source policies retain their status. See [Section 11 architecture module](composition/shared/resilience.md).

*Section responsibility (authoring guidance, not normative design):* Define operational outcomes and system-level failure behavior. Leave detailed recovery mechanisms and operating procedures to downstream designs.

### 11.1 System startup and shutdown

See the [composed architecture for Section 11.1](composition/shared/resilience.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 11.2 Dependency availability

See the [composed architecture for Section 11.2](composition/shared/resilience.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 11.3 Failure domains

See the [composed architecture for Section 11.3](composition/shared/resilience.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 11.4 Degraded operation

See the [composed architecture for Section 11.4](composition/shared/resilience.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 11.5 Recovery objectives

See the [composed architecture for Section 11.5](composition/shared/resilience.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 11.6 Backup and restoration

See the [composed architecture for Section 11.6](composition/shared/resilience.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 11.7 System upgrade and migration

See the [composed architecture for Section 11.7](composition/shared/resilience.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 11.8 Operational monitoring

See the [composed architecture for Section 11.8](composition/shared/resilience.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 11.9 Administrative responsibilities

See the [composed architecture for Section 11.9](composition/shared/resilience.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

## 12. Extensibility and Architectural Evolution

**Status:** Composed for coherent owner baseline review; already approved source policies retain their status. See [Section 12 architecture module](composition/shared/conformance.md).

*Section responsibility (authoring guidance, not normative design):* Define deliberate extension and change boundaries without authorizing future functionality.

### 12.1 Extensibility objectives

See the [composed architecture for Section 12.1](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 12.2 Approved extension boundaries

See the [composed architecture for Section 12.2](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 12.3 Provider replacement

Apply the independent provider composability requirement (D01-23 in Section 1.5) and technology replacement boundaries in Section 9. Any replacement design must preserve user ownership, validated capability contracts and lifecycle obligations, and account for provider-specific persisted state and migration feasibility.

See the [composed architecture for Section 12.3](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 12.4 Client extensibility

See the [composed architecture for Section 12.4](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 12.5 Future deployment models

D01-24 requires simple V1 infrastructure and a deliberate distinction between V1 deliverables and possible future deployment technologies. A cloud-hosted family service and Kubernetes or other distributed orchestration are potential later concerns, not committed capabilities or current installation prerequisites.

See the [composed architecture for Section 12.5](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 12.6 Deferred capabilities

See the [composed architecture for Section 12.6](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 12.7 Architectural evolution constraints

See the [composed architecture for Section 12.7](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

## 13. Architectural Conformance and Verification

**Status:** Composed for coherent owner baseline review; already approved source policies retain their status. See [Section 13 architecture module](composition/shared/conformance.md).

*Section responsibility (authoring guidance, not normative design):* Establish system-level conformance criteria, traceable requirement allocation and evidence obligations, complementary to the incremental outcome design and software-level architectural verification.

### 13.1 System requirement traceability

See the [composed architecture for Section 13.1](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 13.2 Requirement allocation

See the [composed architecture for Section 13.2](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 13.3 Downstream design conformance

See the [composed architecture for Section 13.3](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 13.4 Architectural verification methods

See the [composed architecture for Section 13.4](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 13.5 System-level acceptance criteria

See the [composed architecture for Section 13.5](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 13.6 Architecture decision records

See the [composed architecture for Section 13.6](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 13.7 Open architectural decisions

See the [composed architecture for Section 13.7](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.

### 13.8 Architecture baseline approval

See the [composed architecture for Section 13.8](composition/shared/conformance.md). Refer to exact governing requirements and the [decision/evidence register](composition/decisions.md) for pending feasibility or owner disposition.
