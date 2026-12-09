# Codex Goal Setting Template

Use this template only after the human assigns one registered task. It activates
the primary session as coordinator for the two named agents in `.codex/agents`.
For maintenance use an unused `MAINT-NN` identifier, not a completed application
task. The setup assignment is `MAINT-01`; its specification is
`docs/governance/AGENT_ORCHESTRATION_SETUP.md`.

/goal Complete authorized task <TASK_ID> using the Mimir Agent Orchestration Protocol defined in docs/governance/AGENT_ORCHESTRATION.md. Achieve independently verified PR merge readiness for the exact candidate head SHA. Preserve all governance requirements, escalate decisions requiring human authority, and stop before merging or initiating another task.

Goal mode does not expand permissions or waive review. See the official
[goal documentation](https://learn.chatgpt.com/docs/long-running-work).
Automatic recovery after allowance exhaustion has not been validated; reconstruct
state from durable PR and Git evidence before continuing an interrupted task.
