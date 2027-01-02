# Mimir Agent Orchestration Protocol

> Under MAINT-02's ASEF adoption, this named-agent protocol is retained as an explicitly opt-in workflow, not the default execution method. See [project policy](../../asef/PROJECT.md). Independence of review, scope, evidence, human authorization and merge boundaries remain mandatory.

## Purpose

Automate the implementation, independent review, and remediation lifecycle of a single human-authorized development task while preserving all repository governance requirements.

## Roles

- **Human:** Owns task assignment, design decisions, protected artifact authorization, risk acceptance, and merge approval.
- **Coordinator:** Owns workflow orchestration, delegation, progress tracking, escalation, and completion verification.
- **Implementation agent:** Owns implementation, testing, PR submission, and remediation.
- **PR review agent:** Owns independent review and verification of remediation.

## Coordinator authority

Only an explicit human assignment to execute an orchestrated task activates this
protocol. The primary Codex session then acts as the coordinator. Ordinary
questions, investigations, and manual sessions do not activate orchestration.

The coordinator must delegate implementation to the `implementation` subagent and independent review to the `pr_reviewer` subagent.

The coordinator must not perform implementation or independent review in place
of the designated subagents, waive findings, or authorize changes reserved for
the human. Subordinate agents must not spawn agents or assume the coordinator
role.

## Workflow

### Phase 1 — Initialization

1. Identify the single human-authorized task.
2. Read AGENTS.md, TASK_GRAPH.json, the applicable task specification, approved decisions, and quality gates.
3. Verify that all prerequisites have merged.
4. Identify explicit task-specific authorizations.
5. Inspect repository and PR state to determine whether this is a new task or a resumed task.
6. Stop if prerequisites, specifications, or authorization are insufficient.

### Phase 2 — Implementation

1. Spawn the implementation agent.
2. Provide the task ID, specification path, authorized scope, and relevant human decisions.
3. Wait for the implementation agent to submit its PR and return validation evidence.
4. Verify that the submitted PR corresponds to the assigned task.
5. Ensure implementation has stopped before independent review begins.

### Phase 3 — Independent review

1. Spawn the PR review agent in a separate subagent thread.
2. Provide the task ID, specification path, PR identifier, base SHA, and head SHA.
3. Require independent inspection of the actual diff and applicable requirements.
4. Wait for the review disposition.

### Phase 4 — Finding remediation

If the review disposition is CHANGES_REQUIRED:

1. Forward the findings and supporting evidence to the implementation agent.
2. Direct remediation only within authorized task scope.
3. Wait for remediation, updated tests, and the new head SHA.
4. Return the updated PR to the review agent.
5. Repeat until all blocking findings are resolved or a legitimate stopping condition is reached.

Never close a finding solely on the implementation agent's assertion that it has been corrected.

Do not permit implementation and review agents to operate concurrently on a changing candidate.

### Phase 5 — Completion verification

Before declaring a task ready for human merge, verify:

- The PR belongs to the assigned task.
- The independently reviewed SHA matches the current PR head.
- All blocking findings have been resolved.
- All Medium findings have been resolved or explicitly accepted by the human.
- All mandatory quality gates have passed.
- Required CI and security checks have passed.
- Protected changes have explicit human authorization.
- Required review evidence is recorded in the PR.

Report the PR as ready for human merge and stop.

Do not merge the PR or initiate another task.

## Human escalation

Stop and request human input when:

- Approved specifications are contradictory or incomplete.
- A protected change requires authorization.
- A public contract or security policy requires a new decision.
- Required checks cannot be executed.
- An external permission or environmental blocker cannot be resolved within existing authority.
- A finding requires explicit risk acceptance.
- The agents cannot resolve a material disagreement with evidence.
- Three remediation rounds have failed to converge.

Consolidate related decisions into a single escalation where possible. Explain the evidence, available options, recommended resolution, and consequences.

Do not escalate routine implementation decisions that remain within approved scope.

## Recovery and continuation

On resumption, reconstruct workflow state from the repository, PR, commit history, review findings, and CI results.

Reuse existing branches and pull requests. Do not duplicate previously completed work.

Verify the current head SHA before accepting previous review results.

Do not assume an earlier agent remains available. Recreate its role when necessary and supply the relevant durable evidence.

## Goal completion

The objective is satisfied only when the assigned PR is independently verified and ready for human merge.

A blocked, interrupted, or budget-limited task is incomplete.

Preserve existing work and communicate the remaining requirements before stopping whenever possible.
