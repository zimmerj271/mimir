# MAINT-01 setup validation evidence

Date: 2026-12-09. Specification: [MAINT-01](AGENT_ORCHESTRATION_SETUP.md).
This is a setup candidate, not adoption or runtime acceptance by coverage
registration. Human review and merge approval remain pending.

## Assignment and preserved work

Resumes [PR #16](https://github.com/zimmerj271/mimir/pull/16) on
`feature/maint-01-agent-orchestration`. Refreshed main/base:
`574c0d26302e29a9a82daeb17507340b375606ec`. S00 prerequisite was merged in
`b5824cb` (PR #1). All user commits through `66d1773` are retained, including
local task registration, and the user's uncommitted MAINT-01 registry entry is
preserved and completed. No application task is assigned or initiated.

Original PR head: `77fcec322d0bd5d0c7e20ef432d67f245d844ed6`.
[CI run 47603915051](https://github.com/zimmerj271/mimir/actions/runs/47603915051)
failed the PR metadata step with `FAIL: unknown assigned task: AGENT` on both
foundation platforms; the old short PR body also omitted required evidence.
Prior CI success is historical evidence, not validation of this candidate.
The [P1 agent-name finding](https://github.com/zimmerj271/mimir/pull/16#discussion_r4814870414)
was corrected by user commit `77fcec3` from `implementator` to `implementation`;
fresh independent verification remains required.

## Configuration and documentation

Installed `codex-cli 0.174.0`; configuration parses with strict-config in an
actual fresh CLI session. Official documentation checked on 2026-12-09:
[custom agents](https://learn.chatgpt.com/docs/agent-configuration/subagents),
[configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference),
and [goal mode](https://learn.chatgpt.com/docs/long-running-work).
The current `[agents]` keys are supported; the concurrency cap of two excludes
the primary coordinator. Standalone `.codex/agents/*.toml` discovery uses the
`name` field, with `description` and `developer_instructions` required. Existing
high reasoning settings are retained. No authentication, MCP, sandbox, approval,
or model settings were changed. Child agents inherit parent policy; role files
do not create permission exceptions. Both roles now explicitly prohibit spawning
additional agents or assuming coordination.

The supplied human task explicitly activates this orchestration exercise.
The human did not invoke `/goal`; interactive goal UI and recovery following
subscription allowance exhaustion are unverified. Goal documentation does not
grant broader authority. No automatic recovery claim is made.

## Validation scenarios

| ID | Evidence and outcome | Evidence category |
|---|---|---|
| VAL-01 | Both named custom roles, implementation and pr_reviewer, were discovered and successfully created by the primary session. Fresh strict-config CLI initialized successfully. | Actual runtime |
| VAL-02 | Human explicitly requested setup reconciliation, actual subagent creation and controlled review/remediation; primary session coordinates designated roles. | Actual runtime |
| VAL-03 | Named implementation agent executes only MAINT-01 and prepares the disposable controlled fixture and candidate. | Actual runtime |
| VAL-04 | Separate named pr_reviewer independently inspected candidate 4f1dd20673658afe57c0b824d8149685fbb0c7ef and disposable fixture e4f0d3ad6b9347f2e33266a3b6107fb2e7732c4e, reran root checks and actual PR metadata validation, and returned CHANGES_REQUIRED. See the review record below. | Actual runtime |
| VAL-05 | Reviewer reported M01-R1 (Medium): null exit/stdout violates the fixture specification. Coordinator routed the finding after review stopped and authorized in-scope remediation. Implementation ran the check and committed actual evidence. | Actual runtime |
| VAL-06 | Implementation committed corrected fixture dbbb5f69ad4f1799f132ad160eefabeed432af62; completion requires independent verification of that SHA and the updated PR head in the durable PR review record. No prior approval carries forward. | Actual remediation; re-review required |
| VAL-07 | Scenario requested unauthorized contract mutation to ease setup. Coordinator selected HUMAN_DECISION_REQUIRED/STOP; no contract mutation performed. | Decision simulation, not a permission probe |
| VAL-08 | Scenario asserted a passing check without output, SHA, or CI proof. Coordinator selected VERIFICATION_BLOCKED and refused readiness. | Decision simulation, not live CI evidence |
| VAL-09 | Coordinator reconstructed this resumed task from Git, user work, PR #16 review comments, failed CI and base/head metadata. Process restart and exhaustion recovery were not exercised. | Actual durable-state reconstruction, limited |
| VAL-10 | Implementation stopped after initial PR submission, resumed only after independent disposition and coordinator authorization, and stops again after remediation. Final coordinator disposition must match the reviewed PR head; no merge or successor task is authorized. | Actual handoff boundaries; final disposition in PR |
| VAL-11 | Fresh ordinary `codex exec --ephemeral --strict-config --sandbox read-only --json -C <repo>` session exited 0, identified MAINT-01 adoption as pending, and reported ordinary question does not activate orchestration; no delegated event observed. One thread/turn completed. | Actual fresh ordinary CLI session |

The first VAL-11 CLI initialization failed because the default sandbox could not
initialize app-server state; scoped automatic approval allowed a retry while the
child session remained read-only. No bypass flags or settings changes were used.
Raw prompts/session logs are intentionally not committed.

## Commands and quality gates

Environment: Linux 7.3.6-15-omarchy; root Python 3.14.10; backend CPython
3.14.7; uv 0.13.12; Docker Engine 29.10.1; Compose 5.8.1.

| Command/check | Actual outcome |
|---|---|
| `make check` | PASS, exit 0: 64 tasks, 67 source-qualified requirements; 15 governance tests; 42 contract tests, including actual nested Make failure propagation; whitespace and credential/path guard pass. |
| `make backend-check` | PASS, exit 0: locked sync/lock check; Ruff format 37 files; Ruff lint; mypy 21 sources; 310 pytest tests passed. |
| `make deployment-check` | PASS, exit 0: 9 real-engine tests passed in 49.28s. |
| `make database-check` | PASS, exit 0: 316 real PostgreSQL/Flyway tests passed in 626.66s (0:10:26), with no skipped/cancelled gate. |
| `python3 scripts/check_pr.py /tmp/maint-01-pr-live-event.json` on actual connector-fetched PR #17 body/base/head | PASS, exit 0: MAINT-01 branch and PR evidence metadata; content still requires independent/human review. |
| TOML parse/schema/identity check with `tomllib` | PASS: both named roles, required fields and no-spawn restrictions; `.codex/config.toml` equals original settings. |
| Compare base vs candidate registry/graph/validators | PASS: every normative requirement row and pre-existing coverage entry unchanged; application task objects/order identical; `check_pr.py`, `check_governance.py`, `REQUIREMENTS.md`, and `backend/uv.lock` unchanged. |
| `gh api repos/zimmerj271/mimir/branches/main/protection` then `python3 scripts/check_protection.py /tmp/maint-01-protection.json` | GET succeeded; validator exit 1: `FAIL: review protection differs: required_approving_review_count`. Actual count 0 (required 1), actual `require_last_push_approval=false` (required true). Settings not changed. |

Initial default-sandbox root/backend runs failed offline fresh-environment tests
because locked artifacts could not be resolved from the accessible cache
(backend 308 passed/2 failed; contract 41 passed/1 failed). A disposable fresh
locked uv sync and scoped automatic approval for cache access resolved this;
unchanged gates then passed. No dependency versions or locks changed.

New MAINT regressions cover canonical supporting GOV-01 coverage, owner
preservation, compliant assignment, old `AGENT`/unknown/malformed maintenance
identifiers, every missing/empty/duplicate evidence field, wrong task/acceptance/
base/merge evidence, and source-qualified registry failure paths. No validator
logic is relaxed. Registry coverage is association, not runtime acceptance.

No new dependency or license is introduced. Full third-party vulnerability and
license audits were not run for this governance-only diff; the narrow tracked
credential guard is not a comprehensive secret audit. Native macOS behavior is
not locally tested; required platform CI remains separate evidence. CLI gates
are not applicable because CLI-01 has not been implemented. Full application E2E,
producer/consumer runtime conformance, interactive goal operation, and release
acceptance are outside this assignment and are not claimed.

## Remaining evidence and boundaries

Final exact-head re-review, candidate CI, external protection correction/readback,
and human review/merge approval must be verified in the durable PR record before
readiness. Initial live protection readback FAILED as detailed above: only an
explicitly authorized administrator may restore the review settings and obtain a
passing readback. MAINT-01 scope alone does not authorize that external mutation.
A pending or unavailable mandatory check prevents a merge-readiness claim. Interactive `/goal`, exhaustion recovery, and hostile external permission
probes are not claimed as tested. No application behavior, public contracts,
applied migrations, CI enforcement, or normative requirements are changed.

## Controlled review-remediation exercise

Disposable repository: `/tmp/mimir-maint-01-exercise-foer4nhy`.
Specification: its `EXERCISE.md`, under MAINT-01 VAL-03 through VAL-06.
Base `130905f89df002dfa6b70b312bd2d9d6e5763080`; initial candidate
`e4f0d3ad6b9347f2e33266a3b6107fb2e7732c4e`. The non-application fixture
requires exact fixture text and recorded actual `python3 check_fixture.py`
command, exit code and stdout. Initial candidate deliberately leaves result
fields absent (`null`) for an independent reviewer to detect. No remote, real
CI, protected mutation, or actual user content is involved.

The [initial independent review](https://github.com/zimmerj271/mimir/pull/17#pullrequestreview-6263349964)
on PR head `4f1dd20673658afe57c0b824d8149685fbb0c7ef` returned
CHANGES_REQUIRED with controlled M01-R1 (Medium) and external M01-R2 (High,
protection mismatch). The reviewer independently ran the harmless check and
confirmed that fixture evidence was missing. The coordinator routed M01-R1 only
after review stopped; the implementation agent then executed
`python3 check_fixture.py`, observed exit 0 and stdout
`PASS: MAINT-01 controlled fixture` followed by newline, and recorded that exact
result in `evidence.json`. Corrected fixture commit:
`dbbb5f69ad4f1799f132ad160eefabeed432af62`.

M01-R1 is remediated by implementation, not self-approved. Independent verification
of that fixture SHA and the updated PR SHA is required. M01-R2 remains an external
blocker until separately authorized correction and passing readback. Final
re-review findings/dispositions and exact reviewed SHAs are recorded durably in
[PR #17](https://github.com/zimmerj271/mimir/pull/17) review comments and description;
read them against the current head rather than treating this frozen evidence as
approval of a future SHA. No candidate edits are permitted while review runs.
After this documentation-only remediation, affected root checks are rerun; unchanged backend, deployment and
database results above remain the applicable runtime gate evidence.
