# Task execution and prerequisite policy

Canonical graph: `TASK_GRAPH.json`; all listed prerequisites must be merged before a task begins. Suggested earliest sequence: S00 → S01 (freeze shared contract) alongside T01/CLI-01 after S00; T02 → T03 → T04 → T05 → T06 → T07 sequential Flyway migrations; then scoped backend auth/archive/inference and Go consumer work as prerequisites permit; Mem0 feasibility T29 precedes actual adapter T31; verified conformance tasks T20–T28; integrated CLI-16A/B/C and DEPLOY-01; then cumulative human release gates. No unapproved parallel branches. S01 is *not* permission to modify runtime code. Backend T41 release gate requires complete application deployment evidence from DEPLOY-01 in its final acceptance, without circular graph prerequisite.

Agent review of actual diff and supporting test evidence must occur in an independent working context. When the [Mimir Agent Orchestration Protocol](AGENT_ORCHESTRATION.md) is active, a distinct PR review subagent thread satisfies the separate-session requirement under the conditions defined in the root [AGENTS.md](../../AGENTS.md). Otherwise, independent review must occur in a separate agent session. 

Critical/High defects block approval; medium defects require correction or explicit human acceptance. 

Shared contracts, SQL, CI, AGENTS and design are protected. All changes to public behavior require prior human specification approval. Historical CLI-12/16 briefs are non-normative in appendices. 

## Development contract freeze and public release acceptance

Owner clarification, 2026-12-05: S01 freezes an approved development baseline,
identified by its Git commit and contract manifest; it does not accept a public
release. Before initial public release acceptance, explicitly owner-approved
corrections may retain contract 1.0.0 even when technically incompatible. Each
requires explicit behavior and compatibility authorization, a documented diff
against the prior approved baseline, identification/reconciliation of affected
producers/consumers/fixtures/downstream tasks, consistent canonical artifacts and
updated checksums, and verification of independently released consumer
dependencies. Escalate if a released consumer needs the superseded baseline.
Independent review, required validation and explicit human merge approval remain
mandatory. This policy does not authorize autonomous changes or successor tasks.

Strict semantic versioning and API migration requirements apply after the first
human-approved public release of Mimir v1. Release acceptance remains the distinct
checkpoint in [release validation](../../RELEASE_VALIDATION.md); record its
approved commit and contract manifest. See the
[canonical version policy](../../contracts/README.md) and the
[T11-R2 disposition](../decisions/T11_CONTRACT_COMPATIBILITY.md).

## Repository maintenance tasks

Use `MAINT-NN` (two decimal digits, starting with `MAINT-01`) for a single,
explicitly human-assigned repository maintenance, development tooling, or
governance task outside the application implementation sequence. Allocate a new,
unused identifier in `TASK_GRAPH.json`; never reuse a completed application or
maintenance task ID. Register `type: maintenance`, a specification, explicit
prerequisites, and supporting acceptance coverage before implementation. The
branch convention is `feature/maint-nn-<slug>` with lowercase letters, for example
`feature/maint-01-agent-orchestration`.

`MAINT-01` is the [agent orchestration setup](AGENT_ORCHESTRATION_SETUP.md),
dependent on merged S00. Maintenance tasks do not alter application task
prerequisites or execution order and do not authorize application development.
They retain the same protected-artifact authorization, mandatory checks,
independent review, explicit human merge approval, and STOP boundaries.

Supporting `task_coverage` in the [acceptance registry](../acceptance/registry.json)
may reference existing source-qualified acceptance requirements without changing
their normative owners, status, or historical verification evidence. MAINT-01
references GOV-01 from `docs/acceptance/REQUIREMENTS.md`; registration is coverage
mapping, not evidence that the orchestration framework passed runtime validation.
See the [setup validation evidence](MAINT-01_VALIDATION.md) for actual outcomes
and pending evidence.
