# Mimir monorepo — authoritative agent instructions

**Status:** approved design handoff, not implemented application. One monorepo contains independently buildable Python backend, Go CLI, root contracts, deployment assets and integration tests. No repository splitting or cross-repository contract copies.

## Authority
1. Explicit human assignment and approved design decisions, security and deletion invariants.
2. Canonical approved `/contracts` OpenAPI/SSE/errors/fixtures when validated by S01; `docs/decisions/FINAL_V1.md` records reconciled requirements.
3. Component architectures, database design, API design and operating contract.
4. Assigned task brief, task graph and acceptance/quality specifications.
5. Idiomatic implementation discretion **only** within authorized scope.

If documents conflict, a public contract is incomplete, a security requirement is ambiguous, or a gate cannot pass: **STOP and escalate with evidence**. Do not invent API fields, bypass tenant scope, weaken tests, or modify protected artifacts. Prefer proven language-idiomatic patterns and composition; make extensions feasible through purposeful interfaces, not speculative frameworks.

## ASEF adoption (MAINT-02 candidate)

Upon authorized merge of MAINT-02, use [ASEF project policy](asef/PROJECT.md) and the applicable [implementation brief](asef/IMPLEMENT.md) or [independent review brief](asef/REVIEW.md). Work from authorized outcomes and existing specifications. Select decomposition, execution strategy and review focus by risk; no dedicated coordinator, implementation or reviewer persona is required by default. Independent review of the exact candidate by a non-producing context remains mandatory, including code, architecture and security concerns as applicable. One assigned task, one reviewable PR, authorized scope, protected artifacts, existing quality gates, separate review, explicit human merge approval and subsequent human reassignment remain binding. MAINT-02 is specifically authorized maintenance work, not authorization for product changes or refactoring. The legacy coordinator protocol below is optional only on explicit human request.

## Paths and roles
- `backend/AGENTS.md`: uv-managed Python/FastAPI, SQLAlchemy 2.x, Flyway, Mem0 behind `MemoryService`.
- `cli/AGENTS.md`: Go modules, Cobra/Bubble Tea, credential and terminal safety.
- `contracts/`: one canonical backend-owned public wire contract, shared in monorepo. S01 establishes initial checksum and validation.
- `deployment/`: local-only Compose, images, secrets, migrations and install lifecycle.
- `docs/governance/`, `docs/acceptance/`: task ownership and evidence.

**Protected:** `/AGENTS.md`, component AGENTS, `/contracts/**`, approved architecture, Flyway history, CI enforcement, governance and requirement records. Modifying these requires explicit authorization; an ordinary feature task does not grant it. Applied SQL migrations are forward-only.

## Mandatory feature-branch STOP boundary
1. Human assigns **one** task. Verify its prerequisites have merged, approved specification revision, task scope and tests. Branch from latest `main`, record base SHA.
2. Implement only approved work, run required checks and report real output, missing tests and known limitations. Do not fabricate results or reduce gates to make CI green.
3. Submit one reviewable PR; **STOP**. A separate agent/session reviews actual diff and evidence (Critical/High block; Medium requires correction or explicit human acceptance; Low may be tracked).
4. Human reviews and explicitly authorizes merge; only an authorized human/delegate merges. Material changes require renewed agent/human review. No automatic merge.
5. Record merged SHA and **STOP again**. No next task without a fresh human assignment. Milestones require cumulative acceptance and human sign-off.
6. When the authorized multi-agent orchestration protocol is active, implementation STOP boundaries apply to the implementation subagent. The coordinator may continue independent review, remediation handoffs, and completion verification as authorized by the orchestration protocol. The mandatory human merge and subsequent task assignment boundaries remain unchanged.

No agent may start, run or merge another task based solely on an earlier approval. Serial execution by default; independent parallel tasks need explicit human authorization and disjoint edit ownership. No secrets, prompts, bearer tokens or personal memory content in logs, artifacts or commits.

## Authorized multi-agent orchestration

A human-authorized development task may be executed through the coordinator-managed workflow defined in `docs/governance/AGENT_ORCHESTRATION.md`.

### Activation and role separation

Orchestration is activated only through explicit human assignment, including a Codex `/goal` objective referencing the orchestration protocol. Ordinary repository questions, investigations, and manual development sessions do not activate orchestration.

Upon activation:

- The primary Codex session assumes the coordinator role and must follow the orchestration protocol.
- The coordinator delegates implementation to the `implementation` subagent and independent review to the `pr_reviewer` subagent.
- The coordinator must not perform implementation or independent review in place of the designated subagents.
- Subordinate agents must not assume the coordinator role or spawn additional agents.

A distinct PR review subagent thread satisfies the independent review session requirement, provided it maintains a separate working context, did not participate in implementation, and independently verifies the actual PR diff and supporting evidence.

### Delegated authority

The coordinator is authorized to manage task delegation, implementation handoffs, independent review, remediation, re-review, and completion verification without additional human approval for routine work within the authorized task scope.

The mandatory implementation STOP boundary remains in effect. Following PR submission or a remediation update, the implementation agent must stop modifying the candidate until independent review is complete and the coordinator authorizes further remediation.

Coordinator authorization does not constitute human approval for protected changes, architectural decisions, scope expansion, or risk acceptance.

### Mandatory boundaries

All existing repository governance, security requirements, quality gates, and human authorization boundaries remain in effect.

Neither the coordinator nor its subordinate agents may:

- Modify protected artifacts without explicit human authorization.
- Make decisions reserved for the human.
- Waive unresolved blocking findings or mandatory validation requirements.
- Bypass security controls, permissions, or branch protection.
- Merge pull requests or initiate subsequent development tasks.

The coordinator must escalate decisions requiring human authority and stop when the assigned PR is independently verified and ready for human merge, or when further progress requires human intervention.

Explicit human merge approval and subsequent task assignment remain mandatory.
