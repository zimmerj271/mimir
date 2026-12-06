Execute governance setup task GOV-ORCH-01, defined in:

`docs/governance/AGENT_ORCHESTRATION_SETUP.md`

I have already created the initial Codex multi-agent configuration, implementation and PR review agent definitions, agent orchestration protocol, and amendments to AGENTS.md.

This is a reconciliation, validation, and acceptance task, not a greenfield implementation.

Begin by inspecting:

- Existing working tree changes.
- `.codex/config.toml`
- `.codex/agents/implementation.toml`
- `.codex/agents/pr_reviewer.toml`
- `AGENTS.md`
- `docs/governance/AGENT_ORCHESTRATION.md`
- `docs/governance/IMPLEMENTATION_SEQUENCE.md`
- Other applicable repository governance.

Preserve my existing changes and reconcile them against the setup specification.

Verify the installed Codex version and consult current official Codex documentation to confirm configuration syntax, custom agent discovery, subagent lifecycle behavior, goal functionality, and applicable limitations.

The intended architecture is the primary Codex session acting as coordinator, directly managing the implementation and PR review subagents. Do not introduce an additional orchestrator subagent or external orchestration infrastructure.

I explicitly authorize narrowly scoped modifications to Codex configuration and governance artifacts necessary to satisfy GOV-ORCH-01, including reconciliation of existing mandatory STOP and independent review requirements with coordinator-managed handoffs.

This authorization does not permit changes to application functionality, contracts, SQL migrations, security requirements, mandatory quality gates, or human merge authority.

Execute the validation requirements in the specification. Use harmless test fixtures or disposable worktrees where appropriate. Demonstrate actual subagent creation and at least one controlled review-remediation cycle.

If configuration changes require a new Codex session before runtime validation is possible, document the required restart and distinguish completed validation from pending validation.

Do not claim that simulated validation establishes actual runtime behavior.

Document findings, corrections, validation results, limitations, and unresolved decisions.

Prepare a governance PR containing the completed setup and validation evidence.

Stop for independent review and human approval. Do not merge the PR or begin an application implementation task.
