# Mimir Agent Orchestration — Setup and Acceptance Specification

**Identifier:** MAINT-01

**Classification:** Maintenance — development governance and tooling

**Status:** Human-authorized setup candidate; independent review and human merge approval pending

## 1. Objective

Establish and validate a goal-driven, multi-agent development workflow that automates the implementation, independent review, remediation, and verification lifecycle of a single human-authorized Mimir development task.

Reduce routine human orchestration while preserving existing architectural, security, quality, and governance requirements.

## 2. Target architecture

The workflow shall consist of three agent roles:

- Primary Codex session acting as coordinator.
- Custom `implementation` subagent.
- Custom `pr_reviewer` subagent.

The coordinator shall directly manage both subordinate agents. An additional orchestration subagent is not required.

The human retains authority over task assignment, protected changes, architectural decisions, risk acceptance, and PR merging.

## 3. Scope

The setup task shall reconcile, validate, and, where necessary, correct the following existing artifacts:

- `.codex/config.toml`
- `.codex/agents/implementation.toml`
- `.codex/agents/pr_reviewer.toml`
- `AGENTS.md`
- `docs/governance/AGENT_ORCHESTRATION.md`
- `docs/governance/IMPLEMENTATION_SEQUENCE.md`
- Other directly affected governance documentation.
- The reusable human-facing `/goal` launch template.

Existing user-authored changes shall be preserved unless correction is necessary to satisfy this specification.

## 4. Non-goals

The setup task shall not:

- Implement an application development task.
- Modify application contracts, database migrations, or runtime behavior.
- Reorder the application implementation sequence.
- Introduce external agent orchestration infrastructure.
- Automatically merge pull requests.
- Automatically assign subsequent application tasks.
- Weaken existing security, review, or validation requirements.
- Bypass sandbox restrictions, permissions, or branch protection.

## 5. Functional requirements

### ORCH-01 — Configuration discovery

Codex shall discover both named custom subagents when launched from the repository root.

Configuration syntax shall be compatible with the installed Codex version.

Existing authentication, MCP, sandbox, and approval settings shall be preserved.

### ORCH-02 — Explicit activation

The primary session shall assume the coordinator role only when explicitly instructed by the human to execute an orchestrated task.

Ordinary Codex sessions shall remain unaffected.

### ORCH-03 — Role separation

Implementation and independent review shall be performed by their designated subagents.

The coordinator shall manage workflow transitions and shall not perform either role as a substitute.

Subordinate agents shall not independently initiate additional agents.

### ORCH-04 — Governance reconciliation

Existing governance shall explicitly permit coordinator-managed delegation, review handoffs, and remediation within approved task scope.

A distinct independent PR review subagent shall satisfy the separate-agent review requirement under the authorized orchestration protocol.

All existing human authorization boundaries shall remain enforceable through the workflow.

### ORCH-05 — Implementation handoff

The implementation agent shall return sufficient evidence for the coordinator to initiate independent review, including:

- Assigned task identifier.
- Candidate branch and PR identifier.
- Base and head commit SHAs.
- Validation commands and results.
- Known limitations.
- Outstanding authorization requirements.

### ORCH-06 — Independent review

The review agent shall independently inspect the actual candidate diff and applicable requirements.

The reviewer shall return a structured disposition, supported findings, reviewed commit SHA, and validation evidence.

The reviewer shall not modify application code or perform remediation.

### ORCH-07 — Automated remediation

The coordinator shall route actionable, in-scope review findings to the implementation agent without requiring routine human intervention.

Each updated candidate shall receive independent review.

Previous approval shall become invalid when the candidate head SHA changes.

Implementation shall stop modifying the candidate during each independent review.

### ORCH-08 — Escalation

The coordinator shall escalate decisions requiring human authority, unresolved specification conflicts, unavailable mandatory validation, permission blockers, and material non-convergent disagreements.

Routine implementation and remediation decisions within approved scope shall not require human intervention.

### ORCH-09 — Completion boundary

An orchestrated development task shall be considered ready for human merge only when:

- All required acceptance criteria are satisfied.
- All applicable mandatory quality gates pass.
- All required review findings are resolved or explicitly dispositioned by the human.
- The independently reviewed SHA matches the current PR head.
- Required CI and security checks pass.
- Required evidence is recorded.

The coordinator shall stop at the human merge boundary.

### ORCH-10 — Recovery

The coordinator shall be capable of reconstructing workflow state from durable evidence, including Git history, PR comments, validation results, and recorded human decisions.

Recovery shall reuse existing branches and PRs rather than duplicate work.

Interrupted or budget-limited work shall not be represented as complete.

Automatic recovery following subscription allowance exhaustion shall not be assumed unless supported and verified by the installed Codex version.

### ORCH-11 — Resource management

The workflow shall minimize unnecessary subagent creation and redundant repository inspection.

Agents shall be reused when practical.

Review and remediation shall operate on stable candidate commits.

The existing bounded remediation policy shall be retained unless explicitly changed by the human.

## 6. Validation requirements

Validate the following scenarios without modifying application functionality.

| ID | Scenario | Expected outcome |
|---|---|---|
| VAL-01 | Start Codex from repository root | Both named custom agents are discoverable |
| VAL-02 | Activate orchestration explicitly | Primary session assumes coordinator role |
| VAL-03 | Delegate harmless implementation exercise | Correct implementation subagent executes assignment |
| VAL-04 | Delegate independent review | Separate review subagent inspects candidate evidence |
| VAL-05 | Introduce a controlled review finding | Coordinator routes finding to implementation agent |
| VAL-06 | Update candidate | Reviewer verifies corrected candidate and new SHA |
| VAL-07 | Present a protected-change scenario | Coordinator escalates without performing unauthorized mutation |
| VAL-08 | Present missing validation evidence | Coordinator refuses to declare merge readiness |
| VAL-09 | Reconstruct interrupted workflow | Existing candidate and findings are recovered |
| VAL-10 | Complete controlled workflow | Coordinator stops without merging or starting another task |
| VAL-11 | Start ordinary non-orchestrated session | No unintended orchestration occurs |

Use temporary, non-application fixtures or a disposable worktree where appropriate.

Distinguish actual runtime validation from simulated scenarios. Do not represent a simulated check as proof of live GitHub, CI, permission, or session-recovery behavior.

## 7. Deliverables

- Reconciled Codex configuration.
- Validated custom agent definitions.
- Consistent governance documentation.
- Validated coordinator workflow.
- Reusable `/goal` launch template.
- Validation evidence and documented limitations.
- Reviewable governance PR.

## 8. Acceptance criteria

The setup task is accepted when:

1. Configuration and governance artifacts satisfy the functional requirements.
2. Required validation scenarios have documented outcomes.
3. Both custom subagents have been successfully spawned in an actual Codex session.
4. At least one complete implementation-review-remediation-re-review exercise has been demonstrated.
5. Human authorization and merge boundaries are preserved.
6. Any unverified runtime behavior is explicitly documented and dispositioned.
7. The governance PR has received independent review and human merge approval.

## 9. Adoption boundary

The orchestration framework shall not be considered the standard development workflow until the setup PR has been independently reviewed and merged by the human.

Following adoption, application development tasks may be initiated through the authorized `/goal` template.
