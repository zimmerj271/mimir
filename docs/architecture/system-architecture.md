# Mimir — System Architecture Document (SAD)

| Attribute | Value |
|---|---|
| Intended repository location | `docs/architecture/system-architecture.md` |
| Date | 2026-12-18 |
| Audience | System-design, software-design, implementation, orchestration and independent architectural-review agents; human design owner |
| Status | Section 1 product baseline finalized; Sections 2.1–2.4 approved; system architecture in development |
| Design phase | Phase 1 — Agent-oriented system architecture |

> **Design status:** The owner has approved the SAD structure and its specification conventions (D01-01–D01-08), the product vision and associated V1 direction (D01-09 in Section 1.1), the local-first deployment and inference direction (D01-10 in Section 1.5), foundational multi-user support (D01-11 in Section 1.4), paid inference fallback (D01-12 in Section 1.5), user-owned remote provider credentials (D01-13 in Section 1.5), first-class local and remote inference (D01-14 in Section 1.5), the product objectives (D01-15 in Section 1.3), the V1 capability and exclusion baseline (D01-16–D01-22 in Sections 1.6–1.7), and the provider composability and simple infrastructure/technology evolution direction (D01-23–D01-24 in Section 1.5). Section 1 is finalized at the product-scope level, including the consolidated problem statement, actors, usage scenarios, assumptions and terminology. Only explicitly approved requirements and decisions are authoritative; explanatory scenarios and definitions do not expand scope. Sections 2.1–2.4 are approved (SYS-FR-001–SYS-FR-062, owner reviews 2026-12-17–2026-12-18). Sections 2.5–13 remain under development, subject to approved constraints referenced within them. Do not infer additional capabilities, technology choices, subsystem boundaries or security behavior from a section heading, example or unfinished entry. No implementation work is authorized by this document's current revision.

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

One system architecture governs the backend and the future CLI/TUI and web software designs. The backend SDD will be developed first; the other SDDs are deferred. Describing context and shared interface boundaries for clients does not authorize their implementation.

### 0.3 Specification authority

The shared conventions in [SDD Section 0 — Document Governance](../design/backend/00-document-governance.md) apply to this document. That section governs normative interpretation, authority, changes, conflict handling, design autonomy, verification and the broader design-development roadmap.

Authority is allocated by subject matter, not by a simplistic rule that one artifact overrides all others.

| Concern | SAD authority | Downstream SDD / contract authority |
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

The SAD is maintained initially as one Markdown document, physically separate from downstream SDDs. The intended logical organization is:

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

The diagram shows intended documentation locations, not an authorization to reorganize the current repository. The paths for future client SDDs are illustrative until those design deliverables are developed.

The SAD is divided into four parts: system foundations (Sections 0–3), system architecture (Sections 4–8), infrastructure and operations (Sections 9–11), and evolution and architectural governance (Sections 12–13).

### 0.6 Design status and change control

#### 0.6.1 Approved Phase 1 structure decisions

The owner approved the following decisions with no additional considerations.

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

The status of an individual section or decision MUST be distinguishable from approval of the entire SAD. Completion of Phase 1 requires owner approval of the coherent system architecture before progression to Phase 2. Phase 1 completion does not authorize implementation or evaluation of the existing codebase in advance of the later design and gap-analysis phases.

**Current next action:** Develop Section 2.5 — Long-term memory from the finalized Section 1 baseline and approved Sections 2.1–2.4, using the original Mimir design as a reconciliation input. SYS-FR-001–SYS-FR-062 are approved. Continue the system requirement sequence at SYS-FR-063; specify applicability, rationale, allocation and verification, and track unresolved downstream design decisions. Approval of an individual section does not constitute overall SAD baseline approval or authorization to implement.


## 1. Purpose, Vision and Scope

**Status:** Finalized product-scope baseline (2026-12-17). Product vision, objectives, V1 capability and exclusion boundaries, provider composability and minimal infrastructure direction are approved through D01-09–D01-24. The problem statement, actors, usage scenarios, assumptions and terminology consolidate those decisions; they do not introduce new functionality. Detailed system requirements, architecture and implementation mechanisms remain pending in subsequent sections.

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
| Limited visibility into automatically acquired information | Basic user control through browsing and individual deletion of managed-memory records; no stronger semantic forgetting guarantee is implied (D01-21). |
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
| Personal memory control | Inspect and individually delete owned managed-memory records without deleting source conversations by implication or promising permanent semantic forgetting. | D01-21 |
| Multiple private users | Distinct local accounts use the same deployment while maintaining separate conversations, memories and remote authorizations; no shared subscription or central remote billing is required. | D01-11, D01-13, D01-22 |
| Interrupted generation | Recover an accepted operation or reconnect to its existing execution state, inspect its authoritative outcome and cancel explicitly where applicable, without silently issuing another generation request. | D01-16, D01-18 |
| Deployment administration and data lifecycle | Provision accounts, configure local infrastructure, maintain the deployment, perform coordinated on-demand backup and restoration, and execute authorized deletion/purge operations while preserving isolation and deletion obligations. | D01-16, D01-20, D01-24 |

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

**D01-16 — Core functional capabilities (owner-approved, 2026-12-17).**

The following capability baseline is approved for V1. Section 2 will formalize independently verifiable normative requirements and Section 3 will establish quality attributes. The table is product scope, not a declaration of specific package boundaries or implementation tasks.

| Functional domain | Approved V1 capabilities |
|---|---|
| Identity and access | Multiple private user accounts; administrator-provisioned accounts; authentication; persistent, revocable sessions; logout, disablement and account deletion; isolated access to user-owned resources. |
| Project management | Create, retrieve, modify and delete projects; optional conversation association and reassignment; project-specific instructions; project affinity as a soft memory relevance signal, not mandatory partitioning. |
| Conversation management | Persist and retrieve conversation metadata, history, user and assistant messages; archive and delete conversations; preserve immutable history through message revisions; branch from selected history; support editing and regeneration through independent branches with inherited history preserved. |
| Model inference | Provider-neutral model discovery, selection, capability validation, generation, streaming and cancellation; first-class local and remote inference; configurable usage-based alternative and preferred subscription-backed route subject to feasibility. See D01-10, D01-12 and D01-14. |
| Provider connections | User-owned remote provider authorizations, credentials and configuration, independent of Mimir identity and data ownership. See D01-13. |
| Working-context management | Assemble application and applicable project instructions, selected conversation history, relevant managed memories and current request within model constraints; preserve trust and owner boundaries and prevent silent loss of mandatory input. Detailed selection, budgeting and serialization semantics remain to be designed. |
| Managed memory | Durable, user-scoped, Mem0-backed memory extraction, consolidation, persistence and semantic retrieval; asynchronous ingestion of eligible committed conversational turns; minimal user-facing browsing and individual deletion. See D01-17 and D01-21. |
| Generation execution and recovery | Durable runs, streaming responses, partial checkpoints, authoritative terminal outcomes, explicit cancellation, status lookup, reconnection/recovery and idempotent accepted-operation recovery; avoid unintended duplicate generation or chargeable replay. |
| Standalone inference | Authenticated one-shot inference outside the persistent conversation archive; temporary protected operational state for recovery; no standalone memory ingestion. See D01-18. |
| Public interfaces | One canonical backend interface serving all future clients, including resource operations, model selection, streaming and recovery. REST/SSE is the original candidate integration strategy to refine and approve in Section 6; exact contracts and versioning are deferred to detailed design. |
| Data lifecycle | Conversation and dependent-branch deletion; user/account data purge including managed memories and provider connections; coordinated backup and consistent restoration preserving deletion obligations. |
| Operations | Repeatable self-hosted installation and upgrade; validated secure configuration; dependency health, structured redacted logs, operational metrics, correlation and controlled maintenance/cleanup; simple V1 infrastructure. See D01-24. |

**D01-17 — Managed-memory architecture (owner-approved, 2026-12-17).**

V1 MUST delegate memory extraction, consolidation, indexing, persistence and retrieval to the replaceable managed-memory provider, initially Mem0. Mimir owns its canonical conversation archive, authorization, ingestion coordination and working-context selection, and MUST NOT build a parallel custom memory engine in V1.

Eligible committed conversational turns are ingested asynchronously; conversation completion does not depend on memory processing completion. Retrieval and ingestion are user-scoped. Standalone, provisional, failed or inherited-only turns do not create new ingestion obligations. Detailed ordering, eligibility, trust/provenance, reconciliation and failure constraints remain subject to Sections 2, 7–8 and the backend SDD.

**D01-18 — Standalone inference (owner-approved, 2026-12-17).**

V1 MUST support one-shot inference without creating a persistent conversation or canonical message history. It supports streaming, cancellation and recovery through protected, bounded-retention operational state, and may retrieve authorized managed memories according to the context policy. Standalone inference MUST NOT enqueue managed-memory ingestion. It is not a guarantee of zero retention, incognito operation or absence of operational artifacts.

**D01-19 — Client boundaries (owner-approved, 2026-12-17).**

The canonical backend is the first development target and MUST be independently implementable and verifiable. CLI/TUI is the first intended client, with its separate SDD and implementation plan after backend design and implementation assessment. Web interface engineering is deferred. No client owns the authoritative conversation archive, managed-memory lifecycle or backend inference orchestration.

**D01-21 — Minimal user-facing managed-memory controls (owner-approved, 2026-12-17).**

V1 MUST allow the authenticated user to browse their own managed memories and request deletion of an individually identified managed-memory record, with no unauthorized cross-user access. V1 retains full account-associated memory purge.

This reverses the historical V1 restriction prohibiting public memory browsing and individual deletion. It does not authorize a custom memory management engine, manual create/edit, natural-language selective forgetting, source-aware semantic erasure or reconstruction. Deleting a managed-memory record does not itself delete its source conversations or guarantee the same fact can never be learned from later eligible input. The architecture must establish precise ownership, deletion outcome, concurrency, re-ingestion and provider capability validation before implementation; do not assume a specific Mem0 mechanism or guarantee.

**D01-22 — Loopback-only inbound access in V1 (owner-approved, 2026-12-17).**

V1 MUST restrict externally accessible client-facing ingress to the deployment host's loopback interface. Private internal infrastructure communication needed for the deployment is permitted subject to approved security and deployment constraints. Direct LAN, public internet and cloud-service ingress are deferred. This does not prohibit explicitly configured outbound remote model inference.

The approved capabilities in this section supersede conflicting historical scope exclusions. Exact interface semantics, provider selections, physical data structures, retention windows, deployment configuration and verification criteria remain subject to the subsequent architecture and SDD review, not inferred from the historical implementation or the capability table.

### 1.7 Explicit exclusions

**Approved exclusion (D01-09):** The agent harness and agentic skill extensions are beyond V1. Future support for these capabilities does not authorize their implementation in the initial release.

**Approved exclusion (D01-10):** Cloud-hosted Mimir as a family service is deferred beyond V1. Remote model inference from a self-hosted V1 is not excluded.

**Approved exclusion (D01-13):** Shared administrator-funded remote inference credentials, shared subscriptions, paid-service resale, central billing and chargeback are outside V1.

**D01-20 — Explicit V1 exclusions (owner-approved, 2026-12-17).**

| Area | Excluded from V1 |
|---|---|
| Agentic functionality | Agent harness, skill execution, autonomous agents, tool-execution workflows and MCP client/server integrations. |
| Expanded AI interaction | General-purpose document ingestion/RAG, voice/audio and multimodal interaction, collaborative conversations, truly ephemeral/zero-retention inference. |
| Client scope | Web application implementation; CLI/TUI engineering is a separate subsequent design and implementation deliverable, not a backend acceptance dependency. |
| Managed memory | Custom extraction, consolidation or indexing engine; manual memory creation/editing; natural-language selective forgetting; source-aware memory erasure/reconstruction; advanced memory revision/audit engine; conversation summarization engine; separate historical-conversation vector search; hybrid/sparse retrieval and custom reranking. Minimal owner-scoped browse and individual deletion are INCLUDED by D01-21. |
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
| Mem0 is the selected initial managed-memory provider. | Validate its compatibility with the required isolation, asynchronous ingestion, retrieval, user browsing, individual deletion and full purge, persistence and local operation requirements before implementation; do not infer that all required capabilities are already proven. |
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
| Managed-memory provider | Replaceable implementation responsible for the memory lifecycle, including extraction, consolidation, persistence, indexing, retrieval and supported deletion operations; Mem0 is the initial V1 provider. |
| Memory ingestion | Processing an eligible source interaction through the managed-memory boundary to allow the provider to extract or consolidate knowledge. |
| Memory retrieval | Selection of relevant authorized managed-memory records for application use, especially working-context assembly. |
| Embedding | A vector representation of information used for applicable semantic retrieval; not itself the authoritative conversation record or necessarily the entire managed-memory record. |
| Working context | Transient, request-specific model input assembled from instructions, authorized selected history, relevant managed memory and the current user request, within applicable model constraints. |
| Generation run | An identifiable execution of an accepted model request with durable operational state and an authoritative outcome, independent of whether a client remains connected. |
| Standalone inference | A recoverable one-shot run outside persistent conversation history, with bounded protected operational retention and no managed-memory ingestion. It is not zero-retention or incognito inference. |
| Individual memory deletion | Deletion of an identified owned managed-memory record; does not imply deletion of its source conversations or permanent prevention of subsequently relearning similar information. |
| Provider replaceability | Ability to substitute an alternative provider implementation behind its own architectural boundary subject to capability, operational and data-migration validation, without fundamental redesign of the system's core responsibilities. |
| Subsystem | Major logical system responsibility; not necessarily an independently deployed service. |
| Deployable unit | A software artifact or process that can be deployed as a unit; not necessarily equivalent to a logical subsystem or software component. |
| Software component | An internal engineering responsibility and boundary whose detailed design belongs in the applicable SDD. |

#### 1.8.3 Section 1 closure

The finalized scope integrates the approved D01-09–D01-24 decisions. The problem statement, intended-user description, scenarios and vocabulary consolidate that baseline without introducing additional capability approvals. No unresolved product-scope decision prevents beginning Section 2. Questions of exact functional semantics, measurable quality attributes, technology feasibility, architecture, security and implementation remain assigned to subsequent sections; they are not resolved by omission. If later exploration exposes a conflict or requires a scope revision, apply Section 0 change control.



## 2. Functional Requirements

**Status:** In development. Sections 2.1–2.3 approved on 2026-12-17; Section 2.4 approved on 2026-12-18; Sections 2.5–2.9 pending design and owner review.

This section specifies independently verifiable functional requirements derived from the approved Section 1 baseline. Requirement identifiers are stable and canonical here. Allocation identifies the system-level responsibility; detailed component allocation and acceptance evidence are established in subsequent architecture, SDD and verification development. Approval of a requirement does not constitute implementation or verification evidence. Pending headings do not authorize additional capabilities.

### 2.1 Identity and accounts

**Status:** Owner-approved, 2026-12-17. All thirteen requirements SYS-FR-001–SYS-FR-013 approved without modification or additional considerations.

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

- **Requirement:** Mimir MUST support authorized initiation of permanent account deletion. An account accepted for deletion MUST be prevented from establishing or retaining authenticated access and MUST transition into the approved account purge lifecycle.
- **Applicability:** Accounts for which an authorized deletion operation has been accepted.
- **Rationale:** Preserve data sovereignty and ensure account deletion cannot leave an active authenticated identity (D01-15–D01-16).
- **Allocation:** Backend service and authorized account administration; purge, deletion fence and restore obligations allocated through Section 2.8; safeguards in Section 8.
- **Verification:** Initiate deletion; verify session revocation, rejection of new authentication and handoff to the authoritative deletion lifecycle.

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
| Account deletion authorization | Include explicit owner-initiated deletion of the owner's own Mimir account and authorized administrator-initiated deletion through restricted maintenance operations. Define authorization and irreversible-operation safeguards in Section 8. Deletion of a Mimir account does not authorize deletion of an external OpenAI, Anthropic or other provider account (SYS-FR-012). |
| Provider identity | Connecting to or disconnecting from a remote provider never replaces the canonical Mimir user identity. Remote entitlement and charges remain user-owned. A fully local user requires no remote provider credential (SYS-FR-013, D01-13–D01-14). |

#### Deferred design decisions and downstream dependencies

| Concern | Assigned design boundary |
|---|---|
| User-owned provider connections, supported authentication methods and connection lifecycle | Section 2.3; Sections 6 and 8; provider integration and security design in the backend SDD. |
| Treatment of already accepted generation runs and background memory jobs following disablement, credential replacement or account deletion | Sections 2.6 and 2.8 and the backend runtime/data lifecycle design; no assumption that an in-flight external call can be undone. |
| Account deletion and cross-store purge, verification, fences and restore safety | Section 2.8; Sections 7–8 and 11; backend SDD. |
| Password hashing and policy, session credential representation, protection, expiration/renewal details, revocation mechanics, authentication throttling, database tenant enforcement, administrator authorization, account deletion safeguards | Section 8 and relevant backend SDD sections. Historical Argon2id, hashed opaque bearer sessions, and PostgreSQL RLS are review inputs, not selected by the functional requirements alone. |
| Exact HTTP and streaming authentication contracts, typed error semantics and browser transport/CSRF requirements for the future web client | Sections 6 and 8, backend API/contract design, and the future client SDDs. |
| Client credential storage | Future client SDDs; retain historical platform keyring and protected-file fallback as inputs to review, not backend implementation requirements. |

The deployment administrator is a trusted infrastructure operator. Application-level authorization and isolation requirements do not imply that a compromised host or unrestricted host administrator cannot access underlying infrastructure. Establish the explicit trust model and administrative safeguards in Section 8.

Section 2.1 is complete at the functional-requirement level. None of the deferred mechanisms is resolved by omission. Begin the next functional domain at SYS-FR-014. Implementation and verification remain pending.

### 2.2 Conversation management

**Status:** Owner-approved, 2026-12-17. All sixteen requirements SYS-FR-014–SYS-FR-029 approved without modification or additional considerations.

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
- **Verification:** Archive and restore conversations; verify they are excluded from default active discovery, history remains accessible, applicable metadata/reassignment/deletion is supported, new inference and branching require restoration, active runs reach terminal state first, and descendants remain unchanged.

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

- **Requirement:** Mimir MUST allow an authenticated user to initiate permanent deletion of an owned conversation and its dependent descendant branches. Once deletion is accepted, affected conversations MUST become inaccessible and MUST NOT accept new operations.
- **Applicability:** Permanent deletion of persistent conversations, including branches whose descendants belong to other own projects.
- **Rationale:** Preserve the integrity of branch lineage and user control of archived information; ensure deletion is not undermined by a descendant project reassignment (D01-16, SYS-FR-001, SYS-FR-017).
- **Allocation:** Conversation management and Section 2.8 — Data lifecycle; accepted-operation fences, execution control, purge/recovery and restore safety in Sections 2.6, 7–8, 11 and the backend SDD.
- **Verification:** Delete an ordinary conversation and a nested branch subtree spanning project associations; verify immediate inaccessibility on acceptance, no new affected operations and preservation of parent/sibling/unrelated conversations; verify the eventual purge and source-work handling according to Section 2.8.

#### SYS-FR-029 — Independence of conversation and managed-memory lifecycles

- **Requirement:** Mimir MUST maintain the conversation archive independently of managed memory. Archiving, branching, reassigning or deleting conversations MUST NOT implicitly modify or delete previously created managed memories. Inherited conversation history MUST NOT, by itself, create additional memory ingestion obligations.
- **Applicability:** All conversation lifecycle operations and associated memory processing.
- **Rationale:** Preserve durable personal memory as a distinct managed information lifecycle, avoiding duplicate ingestion of inherited content (D01-16, D01-17, D01-21).
- **Allocation:** Conversation management, Section 2.5 — Long-term memory and Section 2.8 — Data lifecycle; precise eligibility, coordination, deletion/ingestion races and provider capabilities in the backend SDD.
- **Verification:** Exercise archive/restore, branch creation, reassignment and subtree deletion; independently verify unchanged existing managed memories and absence of inherited-only ingestion. Verify individual memory deletion leaves the archive unchanged and account purge encompasses both stores under their respective lifecycle requirements.

#### Reviewed behavioral policies and design boundaries

These dispositions record the reviewed functional interpretations of SYS-FR-014–SYS-FR-029. The exact contracts, representations, transitions, transaction boundaries and operational limits remain assigned to downstream design. Examples clarify the approved behavior; they do not independently approve capabilities.

| Concern | Reviewed policy and requirement relationship |
|---|---|
| Project organization | Projects have stable identity, name, optional description and optional instructions. Associated conversations may be listed; a project may be empty. Projects are not separate tenants. Nested, shared and collaborative projects are not V1 requirements (SYS-FR-014–SYS-FR-015). |
| Project instructions | Changes affect subsequent conversational inference under the applicable project's context policy, not historical archive contents or previous responses. Instruction snapshot timing, precedence, trust and budgeting remain for Section 2.4 (SYS-FR-015). |
| Conversation creation | Explicit conversation creation may be empty and may optionally associate an owned project; it MUST NOT itself invoke inference or enqueue ingestion. Ordinary branch creation follows the separate branch rules. Standalone inference does not create a persistent conversation (SYS-FR-016, SYS-FR-023, D01-18). |
| Project association | A conversation belongs to zero or one own project. Assign, move and unassign are metadata changes, independent of branch lineage. Future requests use the applicable current association; earlier archive, existing memories and descendants are not rewritten. The project relevance hint is soft, not a memory partition (SYS-FR-017, D01-16). |
| Project deletion | Reject nonempty project deletion, including projects with archived conversations. Require explicit reassignment, unassignment or deletion of associated conversations before deletion. No automatic detach or cascade; define the race with new association and in-progress deletion in the downstream design (SYS-FR-018). |
| Conversation discovery | Support stable individual lookup, rename, project filtering, active/archived distinction, bounded listing and deterministic recent-activity ordering. The exact definition of activity, tie-breaking, pagination and consistency policy remain pending; no semantic history search or automatic title generation required (SYS-FR-019–SYS-FR-020). |
| Archive versus working context | The backend returns the complete visible ordered history, including immutable inherited prefixes. Model context limits govern working-context selection, not access to the full archive. Clients MUST NOT be responsible for reconstructing branch lineage to retrieve canonical history (SYS-FR-020). |
| Message persistence | Accepted conversational user content persists before associated inference starts and remains visible on execution failure. Successful final assistant content is authoritative; streamed provisional content and interrupted partial checkpoints are execution artifacts, not successful messages. Finalization/ingestion coordination is specified in Sections 2.5–2.6 (SYS-FR-021). |
| Conversation archiving | Reversible, non-destructive archive state; hide archived conversations from default active discovery while allowing authorized history access, reassignment, restoration and deletion. Restore before new inference, historical editing, regeneration or branching. An existing generation must reach a terminal state before archiving; archive is not an implicit cancellation. Archiving a parent does not archive descendants. Exact metadata mutations, active-run conflict responses and races remain downstream (SYS-FR-022). |
| Branch identity and content integrity | A branch is a distinct conversation with an immutable exact visible historical prefix; nested branches are supported. The new branch initially inherits the source project and is independent thereafter. Ordinary branch creation starts no inference and creates no inherited-only ingestion obligation. Physical snapshot representation and validity rules are not fixed by this functional requirement (SYS-FR-023). |
| Historical editing | Direct historical assistant message modification is not a V1 capability. For an eligible user message, derive a new conversation with the history strictly preceding the selected message and its replacement; do not inherit the original selected message or later suffix. Any replacement response generation requires explicit authorization; the exact operation composition remains downstream (SYS-FR-024). |
| Regeneration | Explicitly authorized new generation for a selected eligible completed assistant response, using its actual associated historical user input. Create an independent conversation with exact history preceding that response; do not mutate the original or infer the triggering input from adjacency alone. Regeneration is not hidden recovery or automatic paid fallback; current provider authorization, context and model selection remain governed by Sections 2.3–2.6 (SYS-FR-025). |
| Concurrency | Retain optimistic concurrency control as the initial architectural direction, with a conversation version distinct from historical message version and conversation identity; detailed mechanisms require further design. At most one nonterminal generation per conversation; independent conversation concurrency is allowed within approved resource bounds (SYS-FR-026). |
| Idempotence | Request retransmission within the supported operation recovery lifecycle must not create duplicate accepted resources or execution/chargeable replay. Exact operation coverage, keys, replay identities, request fingerprints and expiry rules belong in Section 2.6 and the backend SDD (SYS-FR-027). |
| Conversation deletion | The selected conversation and dependent descendant subtree are the deletion scope, based on lineage rather than project. Parent, sibling and unrelated conversations remain. Acceptance prevents further access/new operations; eventual purge, cancellation, late completion prevention and restore safeguards are Section 2.8 obligations. Previously created managed memories remain unchanged (SYS-FR-028–SYS-FR-029). |
| Memory boundaries | Archive and managed-memory lifecycle are distinct. New eligible committed turns may be ingested, including a new completed response on a branch with inherited input under Section 2.5 eligibility rules, but inherited-only history is not new ingestion. Existing memories remain unchanged by ordinary archive operations. Individual memory deletion and account purge retain the separate approved semantics (D01-17, D01-21, SYS-FR-012, SYS-FR-029). |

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
| Message-level permanent deletion | Not a V1 capability; conversation subtree deletion and distinct managed-memory deletion remain supported. |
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
| Memory eligibility, provenance and exact behavior of a newly completed branch turn with inherited input, deletion/ingestion races and provider capability verification | Sections 2.5–2.6 and 2.8; backend SDD. |
| Run lifecycle, one nonterminal run constraint, archive-vs-run races, accepted operation recovery/idempotence, durable finalization/checkpoints and explicit cancellation | Section 2.6; Sections 7, 11 and backend SDD. |
| Discovery, active/default selection, history export and paging behavior, exact input/output metadata, supported edits and versions | Sections 2.7, 6–7; backend SDD and future client SDDs where applicable. |
| Subtree deletion fence, concurrent reassignment/deletion, purge, cancellation of source jobs and restore safety | Section 2.8; Sections 7–8 and 11; backend SDD. |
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
| Multiple connections | Support multiple owner-authorized remote connections, including distinct routes to one vendor. Users may inspect nonsecret configuration/authorization status, establish, renew/replace, disable and remove their own connections. Neither provider authorization nor its removal changes the Mimir identity. Define in-flight and queued work treatment, revocation, credential retention and account purge downstream (SYS-FR-036–SYS-FR-037). |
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
| Connection removal, credential and execution provenance lifecycle, account deletion and retention | Section 2.8; Sections 7–8 and 11; backend SDD. |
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
| Accepted context consistency | Bind accepted inference to applicable coherent conversation state, model/connection configuration and project instructions; subsequent ordinary edits/preferences do not silently substitute newer versions for accepted work. Retrieve memory during context gathering, recognizing its eventual consistency. Revalidate applicable ownership, deletion fences, local-only policy and provider authorization before execution. No automatic new generation to reconstruct lost context. Define identity/snapshot representation, concurrent acceptance, queued work, revocation and safe retry rules in Sections 2.6–2.8 and 7–8 (SYS-FR-054). |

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
| Memory retrieval query, bounded follow-up grounding, provider-returned relevance, project affinity, memory identity/provenance and result limitations, memory-provider timeout and stale/deleted records | Section 2.5; Sections 7–9 and backend SDD. |
| Accepted context binding, queued state and revalidation, atomic acceptance, cancellation, safe replay/retry and terminal execution outcomes | Section 2.6; Sections 7–8 and backend SDD. |
| Standalone/project/conversation request selection and client-visible degraded/failed/normal states | Section 2.7; Section 6 and future client SDDs. |
| Context and operational metadata retention, deletion, and restoring prior snapshots | Section 2.8; Sections 7–8 and 11 and backend SDD. |
| Normalized context representations, provider role/serialization mappings, effective context capacities and supported output controls, exact tokenization or conservative estimation | Sections 6, 8–9 and backend SDD. |
| Coherent history units, candidate ordering/tie-breaking, recent-history soft targets, memory caps, oversized unit policy, exact duplicate equivalence and deterministic reconciliation | Backend SDD; information constraints in Section 7 and measurable verification in Sections 3 and 13. |
| Ownership checks, instruction trust boundaries, context access, diagnostic redaction and provider authorization | Section 8 and backend SDD. |
| Model/resource configuration, observability and feasibility of selected provider capabilities | Sections 3, 9–11 and backend SDD. |

Section 2.4 is complete at the functional-requirement level. Begin Section 2.5 with SYS-FR-063. Exact context algorithms, numerical policy defaults, operational state and compatibility mechanisms remain subject to downstream design approval; implementation and verification remain pending.

### 2.5 Long-term memory

*Pending:* Determine memory ingestion, retrieval and lifecycle capabilities.

### 2.6 Execution management

*Pending:* Determine execution, lifecycle, cancellation and control capabilities.

### 2.7 Client interaction

*Pending:* Determine required client-facing system capabilities without specifying client implementation.

### 2.8 Data lifecycle

*Pending:* Determine required retention, deletion, recovery and export capabilities.

### 2.9 Administration

*Pending:* Determine required installation, configuration and administration capabilities.

## 3. Quality Attributes and Constraints

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Establish architecturally significant quality requirements and trade-offs, using scenarios and the requirement template in Section 0.

### 3.1 Performance and responsiveness

*Pending:* Establish expected latency and responsiveness in defined environments.

### 3.2 Resource efficiency

*Pending:* Establish relevant resource consumption constraints.

### 3.3 Scalability and concurrency

*Pending:* Establish supported scale and concurrency expectations.

### 3.4 Availability and reliability

*Pending:* Define expected behavior during normal operation and failures.

### 3.5 Data integrity and durability

*Pending:* Establish information preservation and correctness requirements.

### 3.6 Security and privacy

*Pending:* Establish system-level security and privacy quality requirements.

### 3.7 Maintainability

*Pending:* Define maintainability characteristics.

### 3.8 Modifiability and extensibility

*Pending:* Define the change characteristics the architecture must support.

### 3.9 Testability

*Pending:* Define the system's verification and isolation requirements.

### 3.10 Observability

*Pending:* Define required system visibility and diagnostic outcomes.

### 3.11 Portability and deployability

*Pending:* Define supported environment characteristics and installation expectations.

### 3.12 Architectural constraints

*Pending:* Identify mandatory system constraints and their drivers.

### 3.13 Quality attribute prioritization and trade-offs

*Pending:* Reconcile competing requirements and document approved prioritization.

## 4. System Context and Boundaries

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Define Mimir in relation to users, external systems and its operating environment.

### 4.1 System context diagram

*Pending:* Provide a system context diagram accompanied by authoritative textual boundary statements.

### 4.2 Human actors

*Pending:* Identify actors and their system-level relationships.

### 4.3 External systems

*Pending:* Identify external systems and services in the operating context.

### 4.4 System boundary

*Pending:* Establish what the system owns and what belongs outside its boundary.

### 4.5 External dependency responsibilities

*Pending:* Specify responsibilities allocated to external dependencies.

### 4.6 Environmental assumptions

*Pending:* Identify relevant operating-environment assumptions.

## 5. System Decomposition and Architectural Strategy

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Establish system-level organization and structural constraints without prematurely designing internal software components. Distinguish a logical subsystem from an independently deployable unit and from a software component.

### 5.1 System architectural strategy

*Pending:* Select and justify the overarching architectural approach.

### 5.2 Logical subsystem inventory

*Pending:* Identify logical system responsibilities and canonical subsystem names.

### 5.3 Subsystem responsibilities

*Pending:* Define each subsystem's purpose and owned obligations.

### 5.4 Responsibility ownership and boundaries

*Pending:* Identify non-responsibilities, responsibility allocation and authoritative boundaries.

### 5.5 Inter-subsystem dependency relationships

*Pending:* Define necessary, permitted and prohibited relationships.

### 5.6 System-level architectural patterns

*Pending:* Establish architecturally significant system-wide patterns and their scope.

### 5.7 Architectural invariants

*Pending:* Define structural properties that the system must preserve.

## 6. Integration and Communication Architecture

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Specify system interface boundaries, integration strategy and communication requirements. Detailed operation contracts and schemas belong to their assigned downstream specifications.

### 6.1 Integration principles

*Pending:* Establish principles governing system integration.

### 6.2 System interface inventory

*Pending:* Catalog required system interfaces and endpoints of communication at system level.

### 6.3 Communication protocols

*Pending:* Establish approved communication and protocol strategies.

### 6.4 Synchronous communication

*Pending:* Define applicable synchronous interaction requirements.

### 6.5 Asynchronous communication

*Pending:* Define applicable asynchronous interaction requirements.

### 6.6 Streaming communication

*Pending:* Define applicable streaming communication requirements.

### 6.7 Interface ownership

*Pending:* Identify responsibility for each shared interface.

### 6.8 Compatibility and versioning

*Pending:* Define architectural compatibility and evolution constraints.

### 6.9 Integration failure boundaries

*Pending:* Establish failure containment, responsibility and expected outcomes across interfaces.

## 7. Data and Information Architecture

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Define system-level information ownership, authority and lifecycle, distinct from database schemas and software-level persistence design.

### 7.1 Information domains

*Pending:* Establish the categories of persistent and transient information.

### 7.2 Authoritative data ownership

*Pending:* Allocate responsibility for information and its mutation.

### 7.3 Sources of truth

*Pending:* Establish authoritative records and distinguish them from representations and projections.

### 7.4 Data persistence strategy

*Pending:* Define persistence obligations and architectural storage strategy.

### 7.5 Information flow

*Pending:* Define movement and ownership transitions across systems.

### 7.6 Derived and replicated data

*Pending:* Define architectural constraints on derived, copied and indexed data.

### 7.7 Consistency and integrity requirements

*Pending:* Establish required consistency and integrity outcomes.

### 7.8 Data lifecycle

*Pending:* Define retention, deletion and lifecycle constraints.

### 7.9 Data portability

*Pending:* Establish required portability and transfer boundaries.

## 8. Security and Trust Architecture

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Define security objectives, trust boundaries and protection obligations. Mechanisms are specified in the applicable SDDs.

### 8.1 Security objectives

*Pending:* Establish security properties and implications for system requirements.

### 8.2 Trust boundaries

*Pending:* Identify trust zones, principals and crossings.

### 8.3 Threat model

*Pending:* Identify assets, threats, assumptions and system-level mitigations.

### 8.4 Identity and authentication strategy

*Pending:* Establish system-level identity and authentication requirements.

### 8.5 Authorization strategy

*Pending:* Establish system-level access-control responsibilities.

### 8.6 User and tenant isolation

*Pending:* Establish isolation properties where applicable to approved scope.

### 8.7 Data protection

*Pending:* Establish required protections for system information.

### 8.8 Secrets and credential management

*Pending:* Establish system-level ownership and protection constraints.

### 8.9 External dependency trust

*Pending:* Establish trust assumptions and controls for external dependencies.

### 8.10 AI-specific security concerns

*Pending:* Establish trust and data-handling requirements for model-facing and retrieved content.

## 9. Technology Architecture

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Establish approved technology selections and explain their fit to the requirements and architecture. Use the technology decision convention in Section 0.

### 9.1 Technology selection principles

Apply the approved provider-replacement and infrastructure-simplicity constraints in [Section 1.5](#15-system-scope) (D01-23–D01-24). Technology selections MUST distinguish V1 deliverables and later-version candidates, including required capabilities, feasibility evidence and acceptable replacement boundaries. No deferred technology becomes required in V1 solely because it is a possible future choice.

*Pending:* Establish the complete decision criteria linked to architectural drivers.

### 9.2 Programming languages and runtimes

*Pending:* Evaluate and approve language and runtime roles.

### 9.3 Application frameworks

*Pending:* Evaluate and approve framework responsibilities and constraints.

### 9.4 Relational persistence technologies

*Pending:* Evaluate and approve relational persistence choices.

### 9.5 Vector and retrieval technologies

*Pending:* Evaluate and approve applicable retrieval and vector technologies.

### 9.6 Managed-memory technologies

*Pending:* Evaluate and approve applicable memory technology choices.

### 9.7 Model inference technologies

*Pending:* Evaluate and approve model execution technologies.

### 9.8 Embedding technologies

*Pending:* Evaluate and approve applicable embedding technologies.

### 9.9 Container and deployment technologies

*Pending:* Evaluate and approve deployment technologies.

### 9.10 Dependency and version compatibility

*Pending:* Establish version, dependency and interoperability constraints.

### 9.11 Technology lifecycle and replacement

D01-23 requires independently replaceable inference and managed-memory providers, including the possibility of a later Mimir-owned implementation. Establish the provider-neutral contracts, compatibility and controlled migration/portability obligations here and in Section 12; do not presume that every provider is interchangeable without validated data migration or capability adaptation.

*Pending:* Establish technology substitution boundaries and lifecycle expectations.

### 9.12 V1 technology deliverables and potential later-version extensions

**Approved authoring requirement (D01-24):** For each significant technology concern, distinguish what must be delivered and validated in V1, the boundary that preserves later evolution, and potential extensions that are explicitly outside V1. Candidate future technologies are informational and do not authorize infrastructure, code or migration work.

| Concern | V1 deliverable/selection | Evidence and constraints | Replacement/evolution boundary | Potential later extension (non-normative) |
|---|---|---|---|---|
| Model inference, memory, storage, deployment and other significant technology concerns | Pending selection | Pending verification design | See the approved constraints in Section 1.5; details pending | Evaluate only if justified by future requirements |

*Pending:* Populate the technology delivery/evolution view after Sections 9.1–9.11 have been designed. This section is not an implementation roadmap; task-level deliverables follow the SDD and implementation planning phases.

## 10. Deployment Architecture

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Define physical deployment topology, runtime resources and environment boundaries, separate from concrete deployment configuration.

### 10.1 Supported deployment environments

*Pending:* Establish supported operating and hosting environments.

### 10.2 Deployment topology

D01-24 requires a simple single-host V1 deployment; distributed orchestration and Kubernetes are excluded. D01-22 restricts client-facing inbound access to loopback. The exact topology and packaging remain pending; remote inference does not require public inbound exposure.

*Pending:* Establish physical runtime topology and placement.

### 10.3 Deployable unit inventory

*Pending:* Identify units that can be deployed independently.

### 10.4 Network topology

*Pending:* Establish network connectivity and exposure boundaries.

### 10.5 Persistent storage topology

*Pending:* Establish placement and ownership of storage resources.

### 10.6 Resource allocation

*Pending:* Establish architectural resource requirements and boundaries.

### 10.7 Hardware acceleration

*Pending:* Establish approved hardware acceleration capabilities and constraints.

### 10.8 Environment configuration

*Pending:* Establish environment-level configuration ownership and requirements.

### 10.9 Deployment isolation

*Pending:* Establish required runtime and infrastructure isolation.

### 10.10 Deployment lifecycle

*Pending:* Establish installation, upgrade and removal boundaries at system level.

## 11. Operational Resilience and Lifecycle

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Define operational outcomes and system-level failure behavior. Leave detailed recovery mechanisms and operating procedures to downstream designs.

### 11.1 System startup and shutdown

*Pending:* Define system lifecycle outcomes and readiness obligations.

### 11.2 Dependency availability

*Pending:* Establish required dependency readiness and availability expectations.

### 11.3 Failure domains

*Pending:* Identify failure boundaries and required containment.

### 11.4 Degraded operation

*Pending:* Determine required behavior when dependencies or capabilities are unavailable.

### 11.5 Recovery objectives

*Pending:* Establish measurable or objectively verifiable recovery and continuity objectives.

### 11.6 Backup and restoration

*Pending:* Establish required backup and restoration scope and integrity.

### 11.7 System upgrade and migration

*Pending:* Establish compatibility and migration obligations.

### 11.8 Operational monitoring

*Pending:* Establish system-level visibility and monitoring outcomes.

### 11.9 Administrative responsibilities

*Pending:* Allocate system-level operational responsibilities.

## 12. Extensibility and Architectural Evolution

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Define deliberate extension and change boundaries without authorizing future functionality.

### 12.1 Extensibility objectives

*Pending:* Identify types of change the architecture should accommodate.

### 12.2 Approved extension boundaries

*Pending:* Establish the boundaries intended to permit extension.

### 12.3 Provider replacement

Apply the independent provider composability requirement (D01-23 in Section 1.5) and technology replacement boundaries in Section 9. Any replacement design must preserve user ownership, validated capability contracts and lifecycle obligations, and account for provider-specific persisted state and migration feasibility.

*Pending:* Establish provider substitution and coupling constraints where applicable.

### 12.4 Client extensibility

*Pending:* Establish client evolution boundaries without specifying client implementations.

### 12.5 Future deployment models

D01-24 requires simple V1 infrastructure and a deliberate distinction between V1 deliverables and possible future deployment technologies. A cloud-hosted family service and Kubernetes or other distributed orchestration are potential later concerns, not committed capabilities or current installation prerequisites.

*Pending:* Identify intended future deployment possibilities, architectural drivers and necessary constraints.

### 12.6 Deferred capabilities

*Pending:* Record deferred features and necessary architectural accommodation, if approved.

### 12.7 Architectural evolution constraints

*Pending:* Establish limits and approval conditions for future structural change.

## 13. Architectural Conformance and Verification

**Status:** Pending design and owner review.

*Section responsibility (authoring guidance, not normative design):* Establish system-level conformance criteria, traceable requirement allocation and evidence obligations, complementary to the backend SDD's software-level architectural verification.

### 13.1 System requirement traceability

*Pending:* Define or reference the derived traceability mapping for approved system requirements.

### 13.2 Requirement allocation

*Pending:* Reconcile system requirements with responsible subsystems and downstream design obligations.

### 13.3 Downstream design conformance

*Pending:* Define how downstream SDDs will be assessed against system requirements and constraints.

### 13.4 Architectural verification methods

*Pending:* Identify appropriate independent reviews, automated fitness checks and other system-level verification methods.

### 13.5 System-level acceptance criteria

*Pending:* Establish acceptance outcomes and evidence derived from approved requirements.

### 13.6 Architecture decision records

*Pending:* Reference authorized decisions and reconcile them with canonical SAD sections.

### 13.7 Open architectural decisions

*Pending:* Track unresolved architectural decisions, affected sections and prerequisites for resolution.

### 13.8 Architecture baseline approval

*Pending:* Record completeness, feasibility, consistency, traceability and owner disposition of the approved baseline.
