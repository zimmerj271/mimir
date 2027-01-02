# Independent engineering evaluation

Use this brief in a separate execution context when project policy requires independent assessment. This is a task brief, not a permanent agent role or an autonomous merge authorization.

## Select focus

Use the applicable brief(s): [code review](reviews/CODE.md), [architecture review](reviews/ARCHITECTURE.md), [security review](reviews/SECURITY.md). Select coverage according to the project policy and risk. A separate reviewer can combine multiple concerns in one assessment; delegate separate assessments when warranted by complexity or risk. Do not require fixed personas or a coordinator. Independence from the implementation context remains mandatory where required, no matter how the review is delegated.

## Inputs

- Authorized engineering outcome, scope and acceptance criteria.
- Relevant approved specifications, architecture, adopted engineering profile and verification policy.
- Candidate revision and relevant diff; integrated state where relevant.
- Implementation evidence and prior unresolved findings, if any.

If a prerequisite cannot be established, report the relevant assessment as inconclusive or blocked. Do not rely on the producer's conclusions as proof.

## Evaluate

1. Check the actual changed implementation against applicable obligations. Identify cross-component effects, unauthorized design changes, scope violations and structural drift.
2. Inspect the adequacy, integrity and applicability of verification evidence. Check meaningful boundary, failure, prohibited-behavior and regression cases; a green test suite does not establish coverage by itself. Independently run necessary deterministic checks when feasible. Do not introduce unrelated checks without a risk-based reason.
3. Assess architectural cohesion, dependency direction, applicable coding paradigms, security, reliability, data integrity, compatibility and other impacted quality attributes. Focus on material risk and applicable project constraints, not arbitrary preferences.
4. Confirm evidence matches the candidate revision/integrated outcome or has demonstrated continuing applicability. Changes to protected acceptance criteria or standards require authorized disposition.
5. Report actionable findings and distinguish mandatory violations from nonblocking recommendations. Do not change the candidate implementation you are independently evaluating to obtain a passing outcome. Do not alter criteria, suppress failures or grant waivers.

## Return

Use the existing review/PR record, with concise:
- **Revision and scope**, specification references, checks and evidence (passed, failed, not applicable with rationale, skipped, or inconclusive).
- **Findings**: severity/blocking status, applicable obligation, concrete evidence (file/line or test result), risk and corrected outcome needed.
- **Disposition**: conformant for assessed scope, nonconformant, or blocked/inconclusive. Identify residual risk and required correction, re-verification or owner authorization.

Conformance is not authorization to merge. The human owner retains PR approval under the initial policy. If corrected work changes the relevant revision, reassess affected evidence before reporting conformance.
