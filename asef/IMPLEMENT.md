# Implementation task brief

Use for an authorized engineering outcome, whether assigned directly or delegated. This is guidance, not a permanent role.

- Establish scope, authoritative requirements, architecture, acceptance criteria, adopted profiles, and relevant repository checks. Inspect existing code and revision before editing. Identify consequential ambiguities or conflicts; escalate only those that affect authority, safety or conformance.
- Select a simple implementation strategy and native tools. Reuse relevant components and patterns; keep internal design decisions autonomous within approved boundaries. For Python OOP, locate the owning package and public interfaces before adding behavior. Do not create unclassified packages or increase structural debt.
- Make coherent, reviewable changes. Preserve contracts, behavior unrelated to the task, security invariants, protected artifacts, and migration history. Never change tests or policies to hide nonconformance.
- Verify the outcome using requirement-derived behavior tests and applicable architecture, security, regression and integration checks. Capture real evidence; report failed, skipped and inconclusive mandatory checks as blockers.
- Deliver the candidate revision, outcome, material design choices, evidence, unresolved risks and status in the project-native record. Arrange required independent assessment in a separate context; remediate findings within authority and reverify the changed revision. Stop at the project acceptance boundary; no self-certification or unauthorized merge.
