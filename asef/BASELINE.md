# ASEF revised candidate baseline
Version 0.1.0-candidate | Owner-approved revision decisions, requirements and reconciliation amendments.

Scope: a project-independent, language-independent engineering assurance environment. This document consolidates the revised candidate approved in the design discussions; it does not claim the original 157 approved requirements were fully reconciled clause by clause. Consult relevant obligations on demand. Normative "shall" expresses mandatory obligations; "should" expresses a preference allowing justified alternatives within authority.

## System intent and foundation decisions

ASEF enables individuals to autonomously develop architecturally sound, secure, reliable and maintainable software beyond their implementation expertise. Humans concentrate on system intent, architecture, consequential decisions and outcome assessment, while progressively delegating execution and verification. ASEF establishes the minimum constraints and assurance mechanisms sufficient for these outcomes.

| Approved ID | Direction |
|---|---|
| R00-01 | Autonomous, architecturally sound software development and capability amplification are ASEF's fundamental purpose. |
| R00-02 | Preserve human authority over system intent and significant decisions; progressively delegate execution and verification. |
| R00-03 | Initially require human PR approval; conditionally autonomous approval is a longer-term objective, subject to demonstrated assurance and explicitly delegated authority. |
| R00-04 | Adopt minimum necessary scaffolding and intentional framework obsolescence. |
| R00-05 | Support language- and project-specific engineering constraints while maintaining a language-independent core. |
| R01-01 | Engineering assurance environment, not a mandatory active orchestration system. |
| R01-02 | Four logical capabilities: specification, governance, assurance and integration; no mandatory separate software components. |
| R01-03 | Native agent execution, including work decomposition and delegation, by default. |
| R01-04 | Repository-centric authoritative context and proportionate documentation. |
| R01-05 | Composable universal principles, reusable language-specific standards and project-specific architectural constraints. |
| R01-06 | Deterministic enforcement and risk-proportionate independent evaluation over procedural supervision. |
| R01-07 | Reuse successful practices and introduce targeted constraints in response to demonstrated deficiencies. |

## Functional requirements

### Engineering specification

**RFR-001 — Engineering intent.** ASEF shall enable the expression and refinement of system intent into unambiguous, verifiable engineering requirements.

**RFR-002 — Architectural specification.** ASEF shall enable the definition of architectural responsibilities, boundaries, contracts, invariants, and significant engineering decisions.

**RFR-003 — Engineering standards.** ASEF shall enable the application of language-specific and project-specific engineering constraints.

**RFR-004 — Acceptance criteria.** Authorized engineering work shall have sufficiently defined outcomes and acceptance criteria to support independent verification.

### Governance

**RFR-005 — Bounded engineering autonomy.** Agents shall be permitted to independently execute authorized engineering work within established requirements, architectural constraints, and applicable engineering standards.

ASEF shall support optional language-specific implementation profiles that establish coding paradigms, structural organization, and implementation conventions. Where such a profile is adopted by a project, its mandatory constraints shall be strictly adhered to and verified as part of engineering acceptance.

Agents shall retain implementation discretion within these constraints.

BR-01: Autonomous engineering execution shall respect authorized work scope, permissions, resource limits, and external-operation boundaries. Required capabilities and execution prerequisites shall be established before affected work proceeds. Concurrent execution shall preserve the integrity of shared resources and integrated engineering outcomes.

**RFR-006 — Decision authority.** Changes to approved system intent, consequential architectural decisions, or authorization boundaries shall require approval from the designated authority.

**RFR-007 — Exception resolution.** Material ambiguity, conflicting requirements, unresolved nonconformance, or decisions exceeding delegated authority shall be surfaced for resolution.

BR-02: Agents shall suspend affected work when mandatory prerequisites are unavailable, authorization cannot be established, or safe continuation cannot be determined. Interrupted or uncertain operations shall be reconciled against authoritative project state before continuation or repetition.

**RFR-008 — Engineering acceptance.** Engineering changes shall be accepted only when applicable verification and authorization requirements have been satisfied. The BR-03 obligation under RFR-011 applies to acceptance.

### Engineering assurance

**RFR-009 — Engineering conformance.** Engineering changes shall be evaluated against applicable functional requirements, architectural constraints, quality attributes, security requirements, and engineering standards.

**RFR-010 — Verification execution.** Applicable verification shall be performed using deterministic mechanisms wherever sufficient, supplemented by independent evaluation where required.

BR-04: Verification shall be derived from authoritative engineering obligations and shall assess relevant behavior, boundary conditions, prohibited behavior, failure scenarios, and regression risks. Significant architectural and design decisions should be assessed before dependent implementation where early evaluation materially reduces engineering risk.

Test-driven development should be the preferred methodology for verifiable behavioral changes. Where an adopted engineering profile or project specification mandates TDD or another engineering methodology, its requirements shall be strictly followed. Independent evaluation must assess the adequacy of relevant tests, not merely whether they pass.

**RFR-011 — Verification evidence.** Engineering outcomes shall be supported by credible, inspectable evidence sufficient to assess conformance and residual risk.

BR-03 (also applies to RFR-008): Acceptance shall be supported by applicable verification evidence associated with the implementation revision or integrated engineering outcome being accepted. Subsequent material changes shall invalidate affected evidence until its continuing applicability is established or verification is repeated.

**RFR-012 — Nonconformance resolution.** Identified mandatory violations shall be corrected or explicitly resolved by an authorized decision before acceptance. Agents must not weaken tests, bypass controls, or redefine criteria merely to obtain a passing result.

### Engineering integration

**RFR-013 — Engineering context.** Agents shall have access to the authoritative engineering specifications, applicable constraints, and relevant project state necessary to perform authorized work.

**RFR-014 — Engineering continuity.** Significant engineering decisions, implementation progress, and applicable verification evidence shall remain recoverable across execution sessions.

**RFR-015 — Native capability integration.** ASEF shall enable the use of existing coding-agent capabilities and engineering tools to fulfill its requirements without unnecessary duplication.

**RFR-016 — Project independence.** ASEF shall support application across different software projects, languages, and compatible agent environments without embedding project-specific implementation assumptions into its core.

BR-08: ASEF shall support proportionate and incremental adoption, identifiable framework versions, authorized upgrades, and removal without requiring reimplementation of the developed software or introducing unnecessary application runtime dependencies. Project-owned specifications, implementation artifacts, and verification evidence shall remain usable independently of ASEF.

Framework improvements should remain evidence-based and authorized, with regression assessment proportionate to their impact.

## Quality attributes

These describe ASEF effectiveness, not universal target application performance thresholds. Quality measures are indicative, not mandatory telemetry or universal numeric thresholds. Define acceptance thresholds where needed and verify them. Do not optimize autonomy or cost at the expense of mandatory assurances.

| ID | Quality attribute and obligation | Illustrative evidence |
|---|---|---|
| RQA-001 | Engineering outcome correctness. ASEF shall provide sufficient assurance that accepted engineering outcomes conform to approved functional requirements, quality attributes, contracts, and acceptance criteria. | Acceptance conformance, functional and integration checks, escaped defects and regressions. |
| RQA-002 | Architectural integrity and maintainability. ASEF shall preserve the structural coherence, maintainability, and architectural conformance of software throughout its evolution. BR-07: Architectural integrity shall include project-proportionate structural complexity, modular cohesion, encapsulation, dependency discipline, and conformance to adopted engineering paradigms and methodologies. | Boundary violations, unauthorized coupling, engineering-profile conformance, structural drift and rework. |
| RQA-003 | Verification credibility. ASEF shall provide credible, inspectable, and sufficiently independent verification evidence to support engineering acceptance decisions. | Obligation coverage, reproducibility, known-defect detection, escaped defects, evidence integrity. |
| RQA-004 | Engineering governance and authority integrity. ASEF shall preserve established engineering authority, authorization boundaries, and applicable security policies throughout autonomous development. | Unauthorized changes/acceptance/deployment, escalation compliance, sensitive information protection, gate bypass. |
| RQA-005 | Engineering autonomy and capability amplification. ASEF shall maximize the proportion of authorized engineering work that agents can successfully complete without unnecessary human intervention, including work beyond the owner's existing implementation expertise. | Interventions and review/rework effort per accepted outcome; distinguish required human approval; capabilities delivered beyond prior expertise. |
| RQA-006 | Outcome-normalized resource efficiency. ASEF shall minimize unnecessary consumption of engineering resources while preserving required engineering assurance and predictable execution costs. | Total lifecycle tokens, human time, execution/verification duration, compute, rework, administrative overhead, comparable cost variability. |
| RQA-007 | Engineering continuity and recoverability. ASEF shall preserve sufficient engineering context and state to enable work to continue accurately across execution sessions, interruptions, and changes in agent environments. | Recovered project context/state/evidence, preservation of decisions, unnecessary repeated work. |
| RQA-008 | Adaptability and simplifiability. ASEF shall accommodate improvements in models, coding-agent environments, and native engineering tooling without unnecessary redesign or loss of engineering assurance. | Adoption effort, model-specific dependencies, custom scaffolding maintenance, successful removal of redundant mechanisms. |

RQA-001–004 establish mandatory assurance priorities; RQA-005–008 are optimization objectives within those boundaries. Minimum mandatory continuity and other functional obligations remain binding. Unauthorized actions and unresolved mandatory violations are not acceptable statistical error rates.

## Architectural constraints

**RAC-001 — Minimum necessary scaffolding.** Introduce framework mechanisms only where justified by engineering needs or demonstrated deficiencies. Remove mechanisms when equivalent assurance can be achieved more simply.

**RAC-002 — Native and deterministic preference.** Prefer native agent capabilities and deterministic engineering tooling over custom orchestration, repeated prompting, and model-based execution of deterministic operations.

**RAC-003 — Verification independence and integrity.** Preserve sufficient independence between implementation and evaluation. Agents shall not manipulate specifications, acceptance criteria, verification mechanisms, or evidence to circumvent engineering obligations.

BR-05: Where independent evaluation is required, it shall occur in an execution context sufficiently independent of the producing context to support impartial assessment. Producing agents shall not independently authorize their own work where separate evaluation or acceptance is required.

**RAC-004 — Composable engineering constraints.** Maintain separation between universal ASEF principles, optional language-specific implementation profiles, and project-specific architectural constraints. Mandatory constraints become binding upon adoption.

**RAC-005 — Explicit acceptance authority.** Engineering acceptance shall remain subject to explicitly authorized policies. Initial PR approval remains human-controlled until further authority is deliberately delegated.

**RAC-006 — Repository-centric context economy.** Maintain authoritative engineering artifacts and provide agents with relevant, concentrated context. Avoid redundant documentation and unnecessary context consumption.

BR-06: Authoritative engineering instructions shall be discoverable through the selected agent environment's supported entry points. Context shall be composed selectively from applicable authoritative specifications, engineering profiles, and project artifacts while preserving their meaning, precedence, and mandatory constraints.

**RAC-007 — Proportionate verification and evidence reuse.** Select verification scope according to engineering impact and risk. Reuse existing evidence only when its continuing applicability can be established.

## Reconciliation history (approved)

| Amendment | Consolidated coverage |
|---|---|
| BR-01 | RFR-005: permissions, scope, resource limits, prerequisites and concurrent execution integrity. |
| BR-02 | RFR-007: interruption and uncertain-outcome recovery. |
| BR-03 | RFR-008 and RFR-011: evidence tied to accepted revision/integrated outcome. |
| BR-04 | RFR-010: specification-derived verification, early assessment, preferred TDD and mandatory adopted methodology, test adequacy. |
| BR-05 | RAC-003: separate context for required independent assessment. |
| BR-06 | RAC-006: discoverable and authoritative selective instruction composition. |
| BR-07 | RQA-002: structural quality and project-authorized methodology. |
| BR-08 | RFR-016: incremental adoption, controlled evolution and disengagement. |

Previous decision D00-12 (project-independent framework validation) is preserved: validate generic framework behavior without introducing project-specific assumptions into the core. Prior successful project practices may inform future engineering profiles and reference validation without making the framework project-dependent. The complete original approved normative text remains unavailable to this reconciliation; this document is the revised candidate, not an assertion that every earlier obligation has been individually retired.
