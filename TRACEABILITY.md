# Requirement-to-task-and-test traceability

S00 introduces the [machine-checked registry](docs/acceptance/registry.json) and
[interpretation notes](docs/acceptance/README.md). The seed below remains the
approved historical ownership input; registry source-qualified IDs preserve
distinct assertions and resolve the approved CLI-16 split without changing tests.

**Target artifact**, to complete before executable API/domain implementation. The source of acceptance IDs is `backend/ACCEPTANCE_TESTS.md`; no test exists simply because a scenario is described.

Every approved task brief must include `Acceptance IDs: ...` pointing to existing acceptance IDs or a newly approved ID; every ID must map to at least one task and a real test file; every contract operation and high-risk invariant must map to an acceptance ID. Unimplemented tests are tracked as **not implemented**, never implicitly passed.

Mandatory matrix columns: `requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence`. Initially all test path/status columns are **unpopulated**. T01/CLI-01 should introduce a CI checker that rejects dangling IDs and, after test paths are populated, missing files. T40 audits cross-component coverage, T41 release blocks on unresolved critical IDs.

Examples to seed the matrix (not test-pass claims): auth/session renewal → T24/CLI-04; conversation reassignment → T25/CLI-05; idempotent creation → T26/CLI-05; accepted-op recovery → T23/CLI-07; SSE/status/cancel reconciliation → T27/CLI-14/CLI-15; account deletion fences → T35; restore safety → T37; cross-tenant memory isolation → T31/T34.

## T16 scoped durable run execution verification

The owner authorized this additive T16 acceptance-to-test mapping.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|
| `RUN-01` | docs/acceptance/REQUIREMENTS.md | T16 executor, T27 recovery conformance | tests/integration/test_database.py | real PostgreSQL and deterministic fake inference | Candidate | Submitted SHA in T16 PR | T12 submission through worker execution, exact assistant revision and ingestion pair, one active run per conversation, immediate and deferred rollback, stale token/generation and lease expiry fencing, and established owner/deletion fences. |
| `INF-01` | backend/ACCEPTANCE_TESTS.md | T16 durable finalization subset | backend/tests/test_run_executor.py, tests/integration/test_database.py | deterministic unit and real PostgreSQL | Candidate | Submitted SHA in T16 PR | Ordered checkpoints, one atomic canonical revision on conversational success, and temporary output with a seven-day expiry on standalone success. |
| `INF-02` | backend/ACCEPTANCE_TESTS.md | T16 durable execution subset | backend/tests/test_run_executor.py, tests/integration/test_database.py | deterministic unit and real PostgreSQL | Candidate | Submitted SHA in T16 PR | Pending and running cancellation, competing terminal outcomes, partial output after interruption, and owner-scoped recovery without replay of started work. |
| `API-TEXT-01` | docs/acceptance/REQUIREMENTS.md | T16 assistant output subset | backend/tests/test_run_executor.py, tests/integration/test_database.py | deterministic unit and real UTF-8 PostgreSQL | Candidate | Submitted SHA in T16 PR | Exact Unicode and byte limit, redacted invalid-output and overflow failure, and no canonical assistant or ingestion on failure. |

The T16 PR records the commands and results. Public SSE and run control,
standalone submission and cleanup, end-to-end recovery conformance, managed
memory I/O, and service-wide restart hardening retain their existing owners.

## T15 scoped Ollama adapter verification

The owner authorized this additive T15 implementation-evidence entry.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| `INFER-01` | docs/acceptance/REQUIREMENTS.md | T15 Ollama adapter | backend/tests/test_inference_ollama.py | fake HTTP transport and opt-in Compose Ollama smoke | Candidate | Submitted SHA in T15 PR | Shared typed port, local Compose endpoint, installed model capability check, scalar validation, lossless transport of in-budget assembled context above the canonical message byte cap, disabled prompt truncation and context shifting. |
| `INF-01` | backend/ACCEPTANCE_TESTS.md | T15 Ollama stream subset | backend/tests/test_inference_ollama.py | fake HTTP transport | Candidate | Submitted SHA in T15 PR | Ordered NDJSON deltas, usage and terminal mapping. Typed errors for malformed frames, context overflow, HTTP errors and timeouts. |
| `INF-02` | backend/ACCEPTANCE_TESTS.md | T15 Ollama stream subset | backend/tests/test_inference_ollama.py | fake HTTP transport | Candidate | Submitted SHA in T15 PR | Cancellation during metadata lookup and generation, early consumer close, interrupted output and request-local cleanup with another run on the shared provider. |

The optional smoke test uses an already-installed local model selected with
`MIMIR_OLLAMA_SMOKE_MODEL` and runs from the private Compose network. Run
`uv run --locked pytest -q tests/test_inference_ollama.py -k live` there.
Durable finalization, crash recovery, public SSE, integration conformance and
release acceptance retain their existing assignments.

## T17 scoped event distribution verification

The owner authorized this additive T17 evidence entry. T18 and T27 retain
ownership of `SSE-02`, including authentication and run visibility, snapshot
recovery, and run behavior after a transport disconnect.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| `SSE-02` | backend/ACCEPTANCE_TESTS.md; contracts/SSE_PROTOCOL.md | T18/T27; T17 internal bus subset | backend/tests/test_event_bus.py | deterministic unit | Candidate; internal bus subset | Submitted SHA in T17 PR | Typed fan-out in publication order, owner/run routing, 256 pending events per consumer, immediate overflow disconnect without blocking other deliveries, cancellation cleanup, and fresh subscriptions without replay. |

## T18 scoped SSE delivery verification

The owner approved this additive implementation evidence. T27 retains run
recovery conformance ownership. The T18 PR records the submitted SHA, command
results and scope of the independent review. This entry records task-level
evidence before milestone and release acceptance.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| `SSE-01` | docs/acceptance/REQUIREMENTS.md; backend/ACCEPTANCE_TESTS.md; contracts/SSE_PROTOCOL.md | T18/T27 | backend/tests/test_run_http.py; tests/integration/test_database.py | deterministic ASGI and real PostgreSQL | Candidate | Submitted SHA in T18 PR | Snapshot replacement, Unicode text without loss or duplication across the real checkpoint/subscribe race, text-only sequence, schema-validated live and reconnect frames. |
| `SSE-02` | backend/ACCEPTANCE_TESTS.md; contracts/SSE_PROTOCOL.md | T18/T27 | backend/tests/test_run_http.py; backend/tests/test_event_bus.py; tests/integration/test_database.py | deterministic ASGI and real PostgreSQL | Candidate | Submitted SHA in T18 PR | Subscriber buffer overflow, keepalive comment, client detach and recovery, fail-closed current authority, typed preflight errors, concealed foreign/fenced/expired resources. |
| `SSE-STAND-01` | backend/ACCEPTANCE_TESTS.md | T18/T27 | tests/integration/test_database.py | real PostgreSQL with deterministic fake inference | Candidate | Submitted SHA in T18 PR | Both run kinds expose authoritative checkpoints and committed completed, failed, cancelled and interrupted states. A rejected terminal commit emits no usage or terminal frame. |

## T14 scoped working-context verification

Acceptance IDs: CTX-01, CTX-02 and CTX-03. The standalone input case in the
T14 brief is covered at the assembler boundary.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| `CTX-01` | backend/ACCEPTANCE_TESTS.md | T14 | backend/tests/test_working_context.py | deterministic unit | Candidate | Submitted SHA in T14 PR | Exact mandatory content and framing. Stable outputs and redacted diagnostics. Request-local concurrent reuse. |
| `CTX-02` | backend/ACCEPTANCE_TESTS.md | T14 | backend/tests/test_working_context.py | deterministic unit | Candidate | Submitted SHA in T14 PR | Exact chronological branch revisions and one current revision. Complete newest turns, provider-order memory admission, canonical serialization, deduplication, capacity redistribution and omission reasons. After memory eviction, final counts reallocate whole history turns newest first against the surviving memories. |
| `CTX-03` | backend/ACCEPTANCE_TESTS.md | T14 | backend/tests/test_working_context.py | deterministic unit | Candidate | Submitted SHA in T14 PR | Exact overhead and margin boundary, typed overflow, whole optional units, final recount and exact decoding of untrusted JSON values with angle, square and curly delimiters escaped. |

Standalone tests exercise an explicit project input, no mandatory archive ID,
allowed memory and degraded or bypassed retrieval. Runtime authorization,
provenance verification, persistence, inference execution and end-to-end
standalone acceptance remain assigned to their existing owners. The isolated
assembler uses a synthetic counter with known token counts for verification.

## T13 scoped inference port verification

Acceptance IDs: INFER-01 (port/fake subset), INF-01 and INF-02 (stream-only subsets).

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| `INFER-01` | docs/acceptance/REQUIREMENTS.md | T13 port/fake; T15 Ollama; T28 conformance | backend/tests/test_inference.py | deterministic unit/fake | Candidate; port/fake subset only | Submitted SHA in T13 PR | Structural typed provider seam; immutable model/provider configuration; capabilities and admission validation; no OpenVINO or real provider |
| `INF-01` | backend/ACCEPTANCE_TESTS.md | T13 stream; T16 durable finalization | backend/tests/test_inference.py | deterministic unit/fake | Candidate; stream subset only | Submitted SHA in T13 PR | Ordered lossless deltas, run identity, contiguous internal event sequence, optional usage and exactly one terminal outcome; malformed provider ordering, byte/scalar boundaries and cleanup failures |
| `INF-02` | backend/ACCEPTANCE_TESTS.md | T13 cooperative stream; T16/T19 durable execution/control | backend/tests/test_inference.py | deterministic unit/fake | Candidate; stream subset only | Submitted SHA in T13 PR | Cancellation before/during generation and completion races, producer interruption, consumer cleanup, concurrent run isolation and no retries after visible output |

This evidence does not claim Ollama compatibility, durable assistant/run/job
atomicity, checkpoint/crash recovery, first-commit-wins durable cancellation,
public SSE serialization/handoff, HTTP authentication or release acceptance.
T14/T15/T16/T18/T19/T28 retain those assigned responsibilities. Internal sequences
count all events; public contiguous text-only sequences remain unchanged.
No normative requirement ownership, broader acceptance status or contract changes.

## T12 scoped atomic submission verification

Owner-approved clarifications and compatibility disposition are recorded in
[T12 compatibility](docs/decisions/T12_CONTRACT_COMPATIBILITY.md) and FINAL_V1.
Acceptance IDs: API-SUBMIT-01, API-TEXT-01, DB-02, DB-05, DB-06 and API-01.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| API-SUBMIT-01; DB-05; DB-06 | docs/acceptance/REQUIREMENTS.md; backend/ACCEPTANCE_TESTS.md | T12 | backend/tests/test_message_submit.py; tests/integration/test_database.py | unit/real HTTP/PostgreSQL | Candidate; literal results in T12 PR | Submitted SHA in PR | One transaction for message/revision/pending run/version/ledger; same-key and CAS races; active-run conflicts; durable replay before version/model checks; expiry boundary/tombstone/unresolved evidence preserved; failed insert/deferred commit rolls back all artifacts |
| `API-TEXT-01` | docs/acceptance/REQUIREMENTS.md | T12; future producers T16/T21/T22 | backend/tests/test_canonical_text.py; backend/tests/test_message_submit.py; tests/contracts/test_t12.py; tests/integration/test_database.py | deterministic unit/contract/real UTF8 PostgreSQL | Candidate; literal results in T12 PR | Submitted SHA in PR | Non-ASCII, combining sequences, controls/whitespace and exact byte/hash preservation; NUL/unpaired surrogate 422, ASCII/multibyte overflow 413 without side effects; no shared string-anchor restriction |
| DB-02; API-01 | backend/ACCEPTANCE_TESTS.md | T12 supporting submission boundary | backend/tests/test_message_submit.py; tests/integration/test_database.py | unit/real HTTP/PostgreSQL | Candidate; literal results in T12 PR | Submitted SHA in PR | Authenticated owner, 404 foreign/missing/fenced/inherited resources, inactive/account-fence 401, browser origin/CSRF, RLS missing scope/off failure, closed schemas, redacted typed failures |

No migrations, dependencies, inference execution, assistant finalization, SSE,
standalone runtime or public operation-lookup/cleanup are implemented by T12.
Established fences are enforced; future fence-writer linearization/deletion/restore
remain T35/T36/T37. T13 retains provider registry/capabilities; T20/T28 retain full
generated-schema/consumer conformance. Candidate checks do not grant review/merge
acceptance, native macOS evidence or release approval. No successor task is started.

## T11 scoped REST and atomic creation verification

Acceptance IDs: API-CREATE-01, API-01, DB-01, DB-02, DB-04, DB-06,
PROJECT-MOVE-01, S01-DISCOVERY and S01-PAGE (the latter two are contract clauses).
Owner-approved T11 extensions are recorded in FINAL_V1 and the T11 brief.
Normative ownership and downstream verification responsibilities remain unchanged.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| `API-CREATE-01; DB-06` | docs/acceptance/REQUIREMENTS.md; backend/ACCEPTANCE_TESTS.md | T11 | backend/tests/test_archive_http.py; tests/integration/test_database.py | unit/real HTTP/PostgreSQL | Candidate; results in T11 PR | Submitted SHA in PR | Atomic project/conversation/branch acceptance, rollback, concurrent identical requests, fingerprint conflicts, original-identity replay before stale parent version/title resolution |
| `API-01; DB-02` | backend/ACCEPTANCE_TESTS.md | T11 supporting resource boundary | backend/tests/test_archive_http.py; tests/integration/test_database.py | unit/real HTTP/PostgreSQL | Candidate; results in T11 PR | Submitted SHA in PR | Closed producers, title bounds, credential/browser guards, 404 owner/fence concealment, cursor integrity/scope, typed dependency failure |
| `DB-01` | backend/ACCEPTANCE_TESTS.md | T11 V009 extension | tests/integration/test_database.py | integration | Candidate; results in T11 PR | Submitted SHA in PR | Fresh/repeat/restart/validate and V008 upgrade/failure rollback/recovery/checksum drift; unchanged RLS/grants/retention and existing operation shapes |
| `DB-04; PROJECT-MOVE-01` | backend/ACCEPTANCE_TESTS.md | T11 HTTP; T25 verification | backend/tests/test_archive_http.py; tests/integration/test_database.py | unit/integration | Candidate; results in T11 PR | Submitted SHA in PR | Both branch modes, null/omitted/explicit titles, immediate/nested inheritance and independent renames; project reassignment/unassignment, CAS and no-op metadata |
| `S01-DISCOVERY; S01-PAGE` | contracts/HTTP_SEMANTICS.md | T11 | backend/tests/test_archive_http.py; tests/integration/test_database.py | unit/real HTTP/PostgreSQL | Candidate; results in T11 PR | Submitted SHA in PR | Strict detail vs summary, completion snapshot race, cancellation eligibility, typed failure, timestamp/UUID keysets and ascending older flattened history under append |

Deletion remains T35/T36 (V003 grants no runtime DELETE). T11 does not claim
production deletion/cleanup, T12/T16 submission/execution, T23 public recovery,
T20/T28 full generated-schema/client conformance or native macOS runtime evidence.
Public project-operation lookup requires an approved contract resolution before T23.

## T10 scoped archive and visibility verification

The owner authorized the T10 fence foundation and these protected-document updates.
The [physical proposal](docs/decisions/T10_CONVERSATION_VISIBILITY.md) was recorded
before V008 implementation (V007 already belongs to merged T09). Public contracts
and normative requirement ownership remain unchanged.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| `DB-02` | backend/ACCEPTANCE_TESTS.md | T10 supporting domain boundary | backend/tests/test_conversations.py; tests/integration/test_database.py | unit/integration | Candidate; results in T10 PR | Submitted SHA in PR | Owner/project/revision rejection, API/worker FORCE RLS, missing actor, reused connection, grant denial |
| `DB-04` | backend/ACCEPTANCE_TESTS.md | T10 | tests/integration/test_database.py | integration | Candidate; results in T10 PR | Submitted SHA in PR | Nested exact inherited prefixes, both branch modes, zero prefix, no inherited text copying or runtime work |
| `DB-05` | backend/ACCEPTANCE_TESTS.md | T10 supporting metadata boundary | tests/integration/test_database.py | integration | Candidate; results in T10 PR | Submitted SHA in PR | Competing version-guarded metadata commits; parent-locked branch snapshots; T12 message concurrency and T36 purge coordination remain deferred |
| `PROJECT-MOVE-01` | backend/ACCEPTANCE_TESTS.md | T10 implementation; T25 verification | tests/integration/test_database.py | integration | Candidate; results in T10 PR | Submitted SHA in PR | Reassign/unassign, stale versions, no-op timestamps, preserved revisions/child project/ingestion provenance |
| `DB-07; LIFECYCLE-02` | backend/ACCEPTANCE_TESTS.md; docs/acceptance/REQUIREMENTS.md | T10 foundation; T36 workflow | tests/integration/test_database.py | integration | Foundation only | Submitted SHA in PR | Established direct/inherited fences, unaffected siblings, concealed detail/run/history, listing/keysets and mutation denial; production acceptance/coordination/cleanup/restore unimplemented |
| `S01-DISCOVERY; S01-PAGE` | contracts/HTTP_SEMANTICS.md | T10 domain; T11 HTTP | tests/integration/test_database.py | integration | Domain only | Submitted SHA in PR | Snapshot-consistent eligibility/metadata/derived run, requested cancellation eligibility, terminal/standalone exclusion, typed exclusive keysets and ascending flattened history |

T10 does not claim HTTP producer/cursor/idempotency conformance, atomic message/run
submission/finalization, production fence establishment, deletion orchestration,
purge concurrency or journal/restore safety. T11/T12/T16/T35/T36/T37 retain these
tasks. No fixture/static check substitutes for runtime proof. Literal commands,
counts, environment, limitations and exact submitted commit are recorded in its PR.

## T09 scoped auth HTTP verification

The owner authorized this entry through the T09-R2 review remediation. The
normative owner assignments in the historical seed and registry are preserved.
These rows record T09's contribution to broader requirements. The exact
submitted remediation commit and renewed review disposition are recorded in
[PR #12](https://github.com/zimmerj271/mimir/pull/12).

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `API-01` | backend/ACCEPTANCE_TESTS.md | T09/T20 | backend/tests/test_auth_http.py; tests/contracts/test_contracts.py | ASGI with fake services; contract agreement | T09 HTTP/error cases implemented; cumulative API verification pending | Remediation head recorded in PR #12 | Canonical login/session/User/Error producer schemas; actual policy and parser rejection responses; strict UTF-8 parsing shared with FastAPI before principal resolution; unrelated HTTP/server failure preservation |
| `SEC-01` | backend/ACCEPTANCE_TESTS.md | T08/T35/T40 | backend/tests/test_auth_http.py; backend/tests/test_auth.py; tests/integration/test_database.py | ASGI with fake services; real PostgreSQL | T09 transport/security contribution implemented; broader security verification pending | Remediation head recorded in PR #12 | Exclusive credentials, stored transport binding before renewal, cookie attributes, Origin/CSRF/Host/HTTPS enforcement, redaction and side-effect denial |
| `API-SESSION-01` | docs/acceptance/REQUIREMENTS.md | T08/T24 | backend/tests/test_auth.py; tests/integration/test_database.py | Deterministic service tests; real PostgreSQL HTTP | T09 integration contribution implemented; cumulative T24 verification pending | Remediation head recorded in PR #12 | test_transport_mismatch_cannot_slide_idle_expiry and test_t09_http_real_roles_renewal_profile_logout cover renewal, metadata-only inspection and logout |
| `AUTH-RENEW-01` | backend/ACCEPTANCE_TESTS.md | T24/CLI-04 | tests/integration/test_database.py; backend/tests/test_auth_http.py | Real PostgreSQL HTTP; ASGI with fake services | T09 HTTP contribution implemented; CLI/cumulative verification pending | Remediation head recorded in PR #12 | Concurrent HTTP reuse resolves the same owner; rejected media/parsing/security PATCH requests preserve stored last_used_at, expires_at, revoked_at and profile values |
| `DB-ROLE-01` | docs/acceptance/REQUIREMENTS.md | T03/T40 | tests/integration/test_database.py | Real PostgreSQL 18/Flyway | T09 V007/profile contribution implemented; cumulative audit pending | Remediation head recorded in PR #12 | test_t09_upgrade_profile_lookup_and_rollback checks cross-owner and direct identity-table denial, role grants and row_security=off failure; HTTP test uses actual auth/API roles |
| `DB-MIG-01` | docs/acceptance/REQUIREMENTS.md | T07/T40 | tests/integration/test_database.py | Real PostgreSQL 18/Flyway | T09 additive migration contribution implemented; cumulative audit pending | Remediation head recorded in PR #12 | Fresh V001–V007 plus V006 upgrade, injected V007 failure/rollback and successful recovery/validate; applied V001–V006 files preserved |

R1/R2 verification at `fb8e5cbf5bea9a83efdd055eeba91446436ac216` passed
`make backend-check` (196 tests), `make check` (10 governance and 37 contract
tests), `make database-check` (241 tests) and `make deployment-check` (9 tests).

The T09-R3 correction verifies JSON syntax using decoded UTF-8 text and supplies
the same cached parsed value to FastAPI. The 117-test HTTP file covers BOM-less
UTF-16LE/BE and UTF-32LE/BE, BOM-prefixed UTF-16/32, both login clients and both
PATCH credential transports. Rejections require canonical 422/no-store errors,
redaction and no auth/profile side effects. Valid UTF-8 controls verify that
non-ASCII values reach the handlers unchanged. Real PostgreSQL HTTP checks also
verify that rejected encoded login/PATCH requests preserve persisted sessions
and profiles, followed by a successful non-ASCII profile update.

Agent-executed R3 validation on Linux, CPython 3.14.7 and uv 0.13.4 passes
`make backend-check` (224 tests, locked sync, Ruff and strict mypy) and the two
T09 database tests via `uv run --locked pytest -c pyproject.toml
../tests/integration/test_database.py -k t09 -q --no-cov` from `backend/`.
Current contract/governance and exact-head CI outcomes, commands, durations and
the submitted SHA are recorded in PR #12. These checks supply scoped T09 evidence.

Native macOS service execution, external browser TLS/server operation, generated
OpenAPI/Go consumer compatibility, future resource/SSE handlers and complete
T20/T24/T28/CLI verification remain outside this evidence. T09 does not establish
cross-user run/job access, purge or full release acceptance.

## Complete acceptance ownership seed (not test execution evidence)

T08 authentication/provisioning coverage → `backend/tests/test_auth.py` and
`tests/integration/test_database.py` (`test_t08_*`). API-SESSION-01 receives
service-level 30-day idle/90-day absolute lifetime, hash lookup and silent
renewal coverage. AUTH-RENEW-01 receives real PostgreSQL concurrent bearer reuse,
absolute ceiling, logout, account disablement and revoked/expired rejection
coverage. SEC-01 receives local administrator provisioning, Argon2id verification,
256-bit bearer issuance/hash-only persistence, restricted routine grants and
credential-table mutation denial coverage. Supporting DB-01/DB-02,
DB-ROLE-01/DB-MIG-01 evidence includes FORCE RLS, pooled transaction context
restoration, fresh/repeat/restart V001–V006, V005 upgrade preserving accounts,
sessions/runtime data, transactional failure/recovery and checksum drift.
Disable/revoke/expiry-during-lock races and competing provision/renewal use real
PostgreSQL transactions; deterministic tests cover crypto/resource bounds,
password-work cancellation and redacted error/secret handling. The owner
explicitly authorized T08's forward-only V006 restricted mutation interfaces;
V001–V005 and public contracts are unchanged. HTTP routes, cookie/CSRF/origin
guards (T09), public producer/consumer conformance (S01/T20/T24), full purge,
restore and cross-user run/job access remain successor work. Normative ownership
and requirement status are unchanged. Literal results, limitations and exact
submitted review SHA belong to the T08 PR.

T07 runtime storage coverage → `tests/integration/test_database.py`
(`test_t07_*`), real PostgreSQL 18/Flyway. Tests cover fresh/repeat/restart
V001–V005; V004 upgrade with retained branch history; deliberate failed V005
rollback/recovery and checksum drift; forced RLS, missing context, row-security-off
failure and actual role grants on all runtime tables; run shapes/owned messages,
one active conversation run, terminal/checkpoint constraints, attempts, exact
successful ingestion pairs, duplicate delivery rejection, competing SQL claims,
per-user ingestion serialization, stale token predicates, lease/reconciliation
shape, attempt bounds, typed operation identities and retention/resolution
boundaries, standalone UTF-8 input/result limits, temporary-input owner isolation
and runtime write denial, and expired-artifact storage shape with input erasure.
This supports DB-01/DB-02/DB-06 and DB-MIG-01; DB-ROLE-01, JOB-01/JOB-02,
RUN-STAND-01/RUN-STAND-02, OP-LOOKUP-01/OP-LOOKUP-02 and SEC-01 receive only
storage/protocol support. Executor/queue/HTTP services, actual lifecycle cleanup,
independent deletion journal/replay, full purge and provider effects remain later
tasks. No normative ownership/status is changed. SQL protocol probes do not prove
the behavior of future production services. The T07 PR records literal command
results, limitations and exact submitted SHA; no public contract has changed.
PR #9 R1 restores architecture section 10's host-volume/backup encryption baseline
without application field encryption or key management. Encryption of host
volumes/backups is not verified by these PostgreSQL storage tests.

T06 supporting branch-storage coverage → `tests/integration/test_database.py`
(`test_t06_*`), real PostgreSQL 18/Flyway. DB-04 covers flattened nested prefixes,
exact inherited revision references, both approved branch boundaries, empty
prefixes and parent append/revision-mutation isolation. DB-01/DB-MIG-01 receive
V004 fresh/repeat/restart, V003 upgrade, transactional rollback/recovery and
checksum-drift support. DB-02/DB-ROLE-01 receive runtime RLS/view isolation,
missing/malformed actor context, least privilege and composite owner FK tests.
DB-05 receives competing branch/append/delete transaction support; DB-07 receives
dependency-FK retention support only. Negative tests reject incomplete, gapped,
reordered, extra or substituted snapshots, immutable-link/reference changes and
invalid branch points; deferred validation survives actor changes and savepoint
rollback. Branch services, HTTP/authentication, version/idempotency transactions,
runtime atomicity, governed subtree purge, memory behavior and complete V001–V005
acceptance remain successor work. Normative ownership/status are unchanged;
actual commands/results and submitted SHA belong to the T06 PR.

T06 review R1 supporting reliability coverage additionally exercises 1,000,
2,000 and 5,000 inherited references from root/nested parents. Transaction-local
PostgreSQL function counters require exactly one full-prefix validator call per
created conversation, including split inserts and multiple branches. Immediate
bounds and deferred exact-prefix failure timing, explicit constraint checks and
attempted extension of empty/complete snapshots preserve DB-04 storage integrity.
Actual timings and revised candidate V004 checksum belong to PR #8; no release
latency target or broader service/runtime acceptance is implied.

T05 supporting archive-local coverage → `tests/integration/test_database.py`
(`test_t05_*`), real PostgreSQL 18/Flyway. The suite covers V003 fresh/repeat/restart,
V002 upgrade rollback/recovery and drift, atomic message/revision pairs, mandatory
selected revisions at commit (including actor-context changes), completed-only
status, same-owner/same-message pointers, immutable message fields/revisions,
consecutive user messages, UTF-8 boundaries, dense numbering, real runtime RLS and
grants, composite owner relationships and competing appends/metadata CAS.
This supplies archive-local DB-01/DB-02/DB-03 and DB-05 storage support, plus
supporting DB-ROLE-01/DB-MIG-01 evidence. Full submission/run/job atomicity, branch
snapshots, inference, deletion and V001–V005 acceptance remain successor work.
The owner-approved clarification is recorded in
`backend/milestones/T05_archive-core-schema.md` and `docs/decisions/FINAL_V1.md`.
Normative acceptance ownership/status remain unchanged; actual results and exact
submitted SHA belong to the T05 PR. The shared contract status mismatch is recorded
for separately authorized reconciliation, not claimed resolved by T05.

T04 supporting identity/session database coverage →
`tests/integration/test_database.py` (the `test_t04_*` cases), using real
PostgreSQL 18/Flyway. This covers V002 fresh/repeat/restart, V001-to-V002 upgrade
and transactional rollback/recovery, checksum drift, owner integrity, exact
case-sensitive logins, restricted pre-authentication lookups, actual runtime
privileges/RLS and transaction-context clearing, session storage/lifetime guards
and competing uniqueness/renewal updates. It supplies the T04 subset of DB-01,
DB-02 and supporting DB-ROLE-01/DB-MIG-01 database evidence. SEC-01,
API-SESSION-01 and AUTH-RENEW-01 receive storage-level support only; password
verification, provisioning/session services, HTTP authentication/renewal and
full V001–V005 acceptance remain unimplemented by this task. Normative acceptance
ownership/status are unchanged. The owner's approved context is recorded in
`backend/milestones/T04_auth-schema.md`; exact results and reviewed SHA belong
to the T04 PR, not this mapping.

T03 supporting role/schema coverage → `backend/tests/test_migrations.py` and
`tests/integration/test_database.py`; deterministic policy failures and real
PostgreSQL 18/Flyway integration. The suite covers V001, runtime privilege denial,
forced-RLS test fixtures and synthetic incremental failure/recovery. DB-ROLE-01,
DB-01/DB-02 and DB-MIG-01 retain their broader not-implemented status until actual
tenant tables and V001–V005 are supplied by later tasks. The registry's T03
`task_coverage` records this partial evidence without changing ownership or
claiming production RLS, full migrations, application readiness or release
acceptance. Actual command evidence and submitted SHA belong to the T03 PR.

T02 DEPLOY-01 configuration/isolation/persistence coverage is implemented by
`backend/tests/test_compose_policy.py` and `tests/integration/test_compose.py`.
The owner-approved T02 networking correction additionally maps to
`backend/tests/test_migrations.py` and `tests/integration/test_database.py` for all
optional migration jobs' policy rejection and live private-network attachments.
Default/backend/migration profile combinations reuse Compose-managed Ollama and
service DNS. Native host-installed Ollama support is retired by
`docs/decisions/COMPOSE_NETWORKING_CORRECTION.md`; the prior host-mode CI result
remains historical evidence. No normative acceptance owner is reassigned.
The real-engine suite uses a test-only backend port probe; application serving,
schema readiness, native macOS runtime and full installation acceptance remain
unverified. OPS-01 retains its not-implemented status for application/recovery
behavior owned by later tasks. Exact commits, commands and real results are in
the T02 PR; neither static policy tests nor a probe establish API correctness.

T01 supporting coverage: GOV-01 (normative source `docs/acceptance/REQUIREMENTS.md`)
→ `backend/tests/test_toolchain.py`, `backend/tests/test_environment.py` and
`tests/governance/test_checks.py`; unit/toolchain integration; executable tests
introduced by T01, with command outcomes and exact reviewed SHA recorded in its
PR. The `task_coverage` mapping in the registry preserves S00/T41 ownership and
does not claim application or final governance acceptance. T01's normative scope
is `backend/milestones/T01_python-toolchain.md` at its recorded main base.

| Acceptance ID | Responsible implementation tasks | Test path / status |
|---|---|---|
| DB-01 | T03–T07 | To create in task PR; NOT IMPLEMENTED |
| DB-02 | T03–T07 | To create in task PR; NOT IMPLEMENTED |
| DB-03 | T03–T07 | To create in task PR; NOT IMPLEMENTED |
| DB-04 | T03–T07 | To create in task PR; NOT IMPLEMENTED |
| DB-05 | T03–T07 | To create in task PR; NOT IMPLEMENTED |
| DB-06 | T03–T07 | To create in task PR; NOT IMPLEMENTED |
| DB-07 | T03–T07 | To create in task PR; NOT IMPLEMENTED |
| CTX-01 | T14 | To create in task PR; NOT IMPLEMENTED |
| CTX-02 | T14 | To create in task PR; NOT IMPLEMENTED |
| CTX-03 | T14 | To create in task PR; NOT IMPLEMENTED |
| INF-01 | T13–T16 | To create in task PR; NOT IMPLEMENTED |
| INF-02 | T13–T16 | To create in task PR; NOT IMPLEMENTED |
| SSE-01 | T18/T27 | To create in task PR; NOT IMPLEMENTED |
| SSE-02 | T18/T27 | To create in task PR; NOT IMPLEMENTED |
| API-01 | T09/T20/T20A | To create in task PR; NOT IMPLEMENTED |
| MEM-01 | T29–T34 | To create in task PR; NOT IMPLEMENTED |
| MEM-02 | T29–T34 | To create in task PR; NOT IMPLEMENTED |
| MEM-03 | T29–T34 | To create in task PR; NOT IMPLEMENTED |
| MEM-04 | T29–T34 | To create in task PR; NOT IMPLEMENTED |
| MEM-05 | T29–T34 | To create in task PR; NOT IMPLEMENTED |
| MEM-06 | T29–T34 | To create in task PR; NOT IMPLEMENTED |
| MEM-07 | T29–T34 | To create in task PR; NOT IMPLEMENTED |
| MEM-08 | T29–T34 | To create in task PR; NOT IMPLEMENTED |
| JOB-01 | T32/T33 | To create in task PR; NOT IMPLEMENTED |
| JOB-02 | T32/T33 | To create in task PR; NOT IMPLEMENTED |
| OPS-01 | T02/T37/T38/T39 | To create in task PR; NOT IMPLEMENTED |
| OPS-02 | T02/T37/T39 | To create in task PR; NOT IMPLEMENTED |
| SEC-01 | T08/T35/T40 | To create in task PR; NOT IMPLEMENTED |
| SEC-02 | T08/T35/T40 | To create in task PR; NOT IMPLEMENTED |
| OBS-01 | T38 | To create in task PR; NOT IMPLEMENTED |
| E2E-01 | T28/CLI-16 | To create in task PR; NOT IMPLEMENTED |
| PERF-01 | T39/CLI-16 | To create in task PR; NOT IMPLEMENTED |
| AUTH-RENEW-01 | T24/CLI-04 | To create in task PR; NOT IMPLEMENTED |
| RUN-STAND-01 | T21/T22 | To create in task PR; NOT IMPLEMENTED |
| RUN-STAND-02 | T21/T22 | To create in task PR; NOT IMPLEMENTED |
| OP-LOOKUP-01 | T23/CLI-07 | To create in task PR; NOT IMPLEMENTED |
| OP-LOOKUP-02 | T23/CLI-07 | To create in task PR; NOT IMPLEMENTED |
| PROJECT-MOVE-01 | T25/CLI-05 | To create in task PR; NOT IMPLEMENTED |
| SSE-STAND-01 | T18/T27 | To create in task PR; NOT IMPLEMENTED |
| CONTRACT-01 | T20/T28/CLI-03/T40 | To create in task PR; NOT IMPLEMENTED |
| CLI-INTEGRATION-01 | T28/CLI-16 | To create in task PR; NOT IMPLEMENTED |


S01 contract-agreement coverage → `tests/contracts/test_contracts.py`,
`scripts/check_contracts.py`, `scripts/contract_protocols.py`, with governed
fixtures under `contracts/fixtures/`. GOV-02 receives OpenAPI 3.1/Draft 2020-12,
reference, fixture/error/version, exact raw-byte checksum and completeness checks.
Positive/negative scenarios support API-SESSION-01/API-01/SEC-01, SSE-01/SSE-02/
SSE-STAND-01, INF-02, LIFECYCLE-02 and OP-LOOKUP-01/02/CLI-REC-01 at the contract
level only. The registry supporting mapping preserves normative ownership and
not-implemented runtime status. The operation/source audit is
[recorded separately](docs/verification/S01_OPERATION_AUDIT.md), and
[execution evidence](docs/verification/S01.md) distinguishes historical provisional
runs from final agent locked contract/toolchain successes and verified human
full backend validation (105 tests; agent local socket IPC is denied). T09/T20/T24/T28 and CLI-03
must validate actual authentication/producer/consumer behavior; T10/T11/T26 and
CLI-05/08/10/11/14/15 validate runtime pagination/selection/scrolling. T12/T16/
T18/T19/T27 validate transactions, fences, provider cancellation and streaming.
No fixture proves database concurrency, TLS, cursor cryptography or runtime
conformance. Candidate 1.0.0 and human approval remain pending.

S01 independent-review R1 is resolved at the contract level by owner-approved
S01-DISCOVERY in [HTTP semantics](contracts/HTTP_SEMANTICS.md): distinct strict
ConversationDetail with required nullable active_run_id, snapshot/visibility and
read-only lifecycle rules, public discovery/status/SSE/history transcripts. R2
normalizes chronological timestamp instants and UUID identities for both keyset
operations. R3 binds authentication checks to referenced parameter/header
definitions and tests semantic mutations after refreshing disposable checksums.
Executable traceability: `tests/contracts/test_remediation.py`, the actual Make
failure probes in `tests/contracts/test_contracts.py`, and governed discovery and
listing fixtures. Runtime owners: T10/T11, conformance T20/T28 and CLI-03/10/11/14/15.
Renewed independent review and human approval remain pending.

## T19 scoped run status and cancellation evidence

The owner approved additive coverage and contract records for T19. Existing
acceptance ownership and downstream conformance obligations remain in effect.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| `API-01`; `S01-CANCEL` | backend/ACCEPTANCE_TESTS.md; contracts/HTTP_SEMANTICS.md | T19 REST implementation | tests/contracts/test_t19.py, backend/tests/test_run_http.py, tests/integration/test_database.py | offline agreement, ASGI and real PostgreSQL | Candidate | Submitted SHA in T19 PR | Canonical Run and Error responses, credential and browser checks before invalid UUID disclosure, owner/fence/expiry concealment, and durable 200/202 snapshot agreement. |
| `INF-02`; `SSE-STAND-01` | backend/ACCEPTANCE_TESTS.md | T19 run control subset | tests/integration/test_database.py | real PostgreSQL and deterministic fake inference | Candidate | Submitted SHA in T19 PR | Idempotent before-claim cancellation, completion and cancellation winning races, rollback on commit failure, preserved partial output after recovery, and no replay or late terminal overwrite. |
| `SSE-02` | backend/ACCEPTANCE_TESTS.md | T19 disconnect/status subset | tests/integration/test_database.py | ASGI and real PostgreSQL | Candidate | Submitted SHA in T19 PR | Disconnect releases the subscriber, leaves the durable run active, and permits GET to recover the later committed result. |

### T20 candidate producer conformance evidence

| Acceptance reference | Evidence path | T20 scope |
|---|---|---|
| `API-01` | [Generated and HTTP conformance tests](backend/tests/test_api_conformance.py), [authentication HTTP tests](backend/tests/test_auth_http.py), [PostgreSQL HTTP tests](tests/integration/test_database.py) | The 19 registered operations, schema drift, redacted typed errors, browser and bearer transport, owner scope, cursor and idempotency regression coverage, and owner-approved response reconciliation. |
| `CONTRACT-01` | [Offline OpenAPI export](backend/src/mimir_backend/export_openapi.py), [producer conformance tests](backend/tests/test_api_conformance.py), [frozen contract and fixture checks](tests/contracts/test_contracts.py), [SSE producer tests](backend/tests/test_run_http.py) | Backend producer and contract-fixture evidence only. CLI-03 owns the independent typed transport and mocks. T28 requires cross-component evidence before full acceptance. |
| `API-TEXT-01` | [Submission tests](backend/tests/test_message_submit.py), [PostgreSQL HTTP tests](tests/integration/test_database.py) | Generated request metadata, scalar Unicode preservation, encoded-byte limit and typed 422/413 with no partial acceptance for the implemented conversation submission. |
| `S01-DISCOVERY` | [Generated detail and summary tests](backend/tests/test_api_conformance.py), [PostgreSQL discovery-to-run test](tests/integration/test_database.py) | Required nullable run UUID, closed detail versus unchanged summary, real owner-scoped detail to status, SSE and canonical history. |
| `API-01`, `API-SESSION-01` | [T20 contract regression tests](tests/contracts/test_t20.py), [authentication HTTP tests](backend/tests/test_auth_http.py), [PostgreSQL HTTP tests](tests/integration/test_database.py) | Canonical typed archive UUID failures after auth. Scoped profile NUL rejection before session or profile writes, exact UTF-8 byte boundaries, and existing omitted/null behavior. |

[T20 verification and remaining gaps](docs/verification/T20.md) lists the
candidate scope. The T20 PR records the tested head and command outcomes.


Deferred producer evidence follows the approved assignments in the
[T20 verification report](docs/verification/T20.md). T20A, T22 and T23 supply
live M4 evidence for T28. T36 deletion and T38 health cases remain deferred at
T28 and require live closure verification at T40. The corresponding final
`CONTRACT-01` status stays open until independent consumer compatibility and
the complete relevant backend producer evidence are available.


## T21 standalone run evidence

The owner authorized these additive test mappings for the T21 domain scope.

| Requirement ID | Normative source | Implementation owner task | Automated test path | Kind | Status | Last verified commit | Evidence |
|---|---|---|---|---|---|---|---|
| `RUN-STAND-01` | backend/ACCEPTANCE_TESTS.md | T21 domain subset | tests/integration/test_database.py (`test_t21_durable_hint_shared_executor_no_archive_or_ingestion`, `test_t21_unavailable_project_uses_no_hint_and_memory_degrades`, `test_t21_memory_isolation_fails_before_provider`, `test_t21_atomic_owner_quota_concurrent_replay_and_rollback`) | Real PostgreSQL and fake providers | Candidate | Submitted SHA in T21 PR | Durable input and project hint, owner-scoped search and provenance, shared executor, durable result, zero new archive or ingestion rows, owned run visibility, and concurrent admission. |
| `RUN-STAND-02` | backend/ACCEPTANCE_TESTS.md | T21 artifact cleanup subset | tests/integration/test_database.py (`test_t21_cleanup_keeps_live_or_unresolved_and_scopes_erasure`, `test_t21_cleanup_completed_prompt_then_expired_result`, `test_t21_unsuccessful_checkpoint_expiry_keeps_terminal_identity`) | Real PostgreSQL | Candidate | Submitted SHA in T21 PR | Owner-scoped erasure after recovery, preservation of live runs and operation evidence, completed result expiry, unsuccessful checkpoint expiry with terminal identity retained. |
| `API-TEXT-01` | docs/acceptance/REQUIREMENTS.md | T21 standalone input subset | tests/integration/test_database.py (`test_t21_invalid_input_project_scope_and_retained_expiry`) | Real PostgreSQL | Candidate | Submitted SHA in T21 PR | Exact UTF-8 boundary and scalar validation before durable standalone acceptance. |
| `DB-01` | backend/ACCEPTANCE_TESTS.md | T21 V010 subset | tests/integration/test_database.py (`test_t21_fresh_restart_migration_and_cleanup_privileges`, `test_t21_v009_upgrade_rollback_validate_and_drift`) | Real PostgreSQL and Flyway | Candidate | Submitted SHA in T21 PR | Fresh/repeat/restart, upgrade with retained data, failed migration rollback and recovery, drift detection, forced RLS and least privilege. |

T22 retains public standalone submission. T23 retains operation-ledger cleanup,
T35 retains full account purge, and T39 retains scheduling and operational
verification. T34 retains real Mem0 integration.

## T22 standalone HTTP evidence

| Requirement ID | Normative source | T22 scope | Evidence path | Status |
|---|---|---|---|---|
| `RUN-STAND-01`, `API-01` | backend/ACCEPTANCE_TESTS.md | Authenticated acceptance and retained replay | `test_t22_lost_ack_replays_durable_receipt_through_terminal_run`, `test_t22_concurrent_quota_is_owner_scoped_and_replay_precedes_admission`, `test_t22_commit_failure_rolls_back_run_and_acceptance` in [real PostgreSQL ASGI tests](tests/integration/test_database.py). Covers lost response, process replacement, owner isolation, lack of archive and ingestion side effects, quota contention and commit rollback. | Candidate, exact SHA in T22 PR |
| `RUN-STAND-02`, `SSE-STAND-01` | backend/ACCEPTANCE_TESTS.md | Existing standalone retention and terminal transport through a public submission | `test_t22_retained_expiry_preserves_evidence_and_fingerprint_precedence` and standalone completion and cancellation in [real PostgreSQL ASGI tests](tests/integration/test_database.py). Covers terminal SSE state and independent result and operation expiry. | Candidate, exact SHA in T22 PR |
| `API-TEXT-01`, `CONTRACT-01` | docs/acceptance/REQUIREMENTS.md and backend/ACCEPTANCE_TESTS.md | Standalone HTTP producer | `test_t22_validation_and_browser_transport_preserve_acceptance_state` in [real PostgreSQL ASGI tests](tests/integration/test_database.py), [generated OpenAPI comparison](backend/tests/test_api_conformance.py) and [golden receipt](contracts/fixtures/standalone-accepted.json). T28 retains cross-client conformance. | Candidate, exact SHA in T22 PR |

## T23 scoped operation recovery and ledger lifecycle

| Acceptance IDs | Candidate evidence | Coverage |
|---|---|---|
| `OP-LOOKUP-01`, `API-01` | [Schema and wire variants](backend/tests/test_api_conformance.py) and [T23 real PostgreSQL HTTP tests](tests/integration/test_database.py) | Closed response variants, project recovery after a lost acknowledgment, atomic project and receipt writes, owner and resource concealment before expiration, typed errors, no prompt in the receipt. |
| `OP-LOOKUP-02` | [T23 replay and cleanup race tests](tests/integration/test_database.py) | Stable receipt and fingerprint conflict before stale expected-version rejection, retained replay racing maintenance, and original resources preserved. |
| `DB-01` | [T23 V011 fresh, upgrade and lifecycle tests](tests/integration/test_database.py) | Real PostgreSQL 18 and Flyway, preserved predecessor checksums, FORCE RLS and maintenance-only bounded cleanup, separate retention windows, historical receipt evidence, and terminal resolution after the original windows. |

The submitted SHA and executed gate results are recorded in the T23 PR.
CLI-07 and T28 retain consumer and cumulative integration verification.

## T24 scoped CLI session continuity verification

This entry records backend acceptance evidence. CLI-04 retains responsibility
for CLI credential storage and process behavior. The T24 PR records the
submitted SHA, validation results and independent review.

| requirement ID | normative source | implementation owner task | automated test path | fake/integration/e2e | status | last verified commit | evidence |
|---|---|---|---|---|---|---|---|
| `API-SESSION-01` | docs/acceptance/REQUIREMENTS.md | T08 implementation, T24 backend verification | tests/integration/test_database.py | FastAPI HTTP and PostgreSQL 18 | Candidate | Submitted SHA in T24 PR | `test_t24_http_concurrent_clients_renew_the_same_bearer`, `test_t24_http_expiry_ceiling_and_fresh_login_fallback` and `test_t24_http_failed_renewal_preserves_state_and_recovers` verify overlapping renewal, ordinary activity extending the 30-day idle deadline, the fixed 90-day ceiling, opaque credential reuse, expiry, fresh login, no refresh route and recovery from a failed renewal. |
| `AUTH-RENEW-01` | backend/ACCEPTANCE_TESTS.md | T24 backend verification, CLI-04 client conformance | tests/integration/test_database.py | FastAPI HTTP and PostgreSQL 18 | Candidate | Submitted SHA in T24 PR | `test_t24_http_concurrent_clients_renew_the_same_bearer`, `test_t24_http_expiry_ceiling_and_fresh_login_fallback` and `test_t24_http_logout_disable_and_bearer_owner_isolation` verify two independent HTTP clients sharing one bearer, expiry and login fallback, current-token revocation, account disablement, credential transport isolation and concealed cross-owner resource access. |

## T25 conversation project reassignment verification

| Requirement | Normative source | Task roles | Evidence | Status |
|---|---|---|---|---|
| `PROJECT-MOVE-01` | backend/ACCEPTANCE_TESTS.md | T10/T11 implement, T25 verifies backend behavior, CLI-05 verifies client conformance | [FastAPI and PostgreSQL 18 integration tests](tests/integration/test_database.py) verify move, explicit unassignment, reassignment, omitted and unchanged association, owner and destination concealment, stale versions, concurrent writes, and commit failure with recovery. They compare canonical reads, immutable message revisions, frozen branch snapshots, child association, and existing ingestion provenance before and after PATCH. | Candidate, tested SHA and results in T25 PR |

The owner approved this additive entry and the split in memory evidence. T25
checks that [the PATCH handler](backend/src/mimir_backend/archive_http.py)
runs only the owner-scoped [conversation metadata service](backend/src/mimir_backend/conversations.py)
and does not call a memory writer. PostgreSQL comparisons verify that ingestion
provenance, jobs and outbox rows remain unchanged. Live verification that the
PATCH leaves an existing Mem0 record unchanged is assigned to the later
[T33 committed-turn ingestion integration](backend/milestones/T33_memory-ingestion.md),
using the [T31 Mem0 adapter](backend/milestones/T31_mem0-adapter.md).
