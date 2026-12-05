# T11-R1/R2 contract compatibility disposition

## Owner decision and scope

On 2026-12-05 the owner acknowledged R2 as a valid compatibility finding against
the frozen S01 development baseline and approved correcting the initial v1
contract in place. Retain shared version **1.0.0** and **/api/v1**, without a new
API major or legacy compatibility layer, for:

- Consistent 1–200-character explicit branch-title validation.
- HTTP 410 `operation_expired` for applicable creation-operation replays.
- T11-R1 rejection of U+0000 in applicable persisted text inputs as HTTP 422
  `invalid_request`, before persistence or operation acceptance.

These are owner-authorized development corrections, not a claim that the accepted
request sets are backward-compatible. The
[independent review](https://github.com/zimmerj271/mimir/pull/14#issuecomment-7242436129)
reviewed `02b41018640e4e5aa37397cc37a106c2c01ef6b9`. R1 is corrected in the
candidate implementation; R2's compatibility disposition is authorized by the
owner. Both still require review of the submitted correction commit, required
validation and explicit human merge approval. No finding is self-approved.

## Exact approved development baseline

| Baseline | Approved Git commit | SHA-256 of raw contracts/manifest.json |
|---|---|---|
| Original S01 freeze, merged PR #11 | `0f5998349f81f0b8a4d77cd46e7e376264df3392` | `e31b8e9232d36a9b374d09f00ca631a5cbb82bd3e949c88ef8350c8de5f0297f` |
| Latest approved baseline and T11 base, including T09/T10 | `d447ebe532fdef6571b377285e004abee3889d7d` | `5db8fd3cc7339ff815285225921cc257ee1a491bb559b5cee30cb0f669cbd1f6` |

The previously submitted T11 commit is an unmerged candidate, not a replacement
approved baseline. Identify the corrected candidate by the exact submitted commit
and new manifest checksum in PR #14; checksums cannot approve it. No historical
contract copy is introduced. The manifest's candidate status remains unchanged
until the established human approval process accepts a specific amendment.

## Compatibility diff against the approved baseline

| Surface | Approved baseline | Corrected T11 candidate | Effect/disposition |
|---|---|---|---|
| Explicit title in either branch request | Empty and 201-character strings validate | Only 1–200 characters validate; invalid titles yield 422 | Technically incompatible request restriction; expressly approved in place |
| Branch title omitted/null; valid explicit title | Schema permits omission/null/string | Same shapes; omitted/null copies the locked immediate parent's current title once, explicit title retained | Existing owner-approved domain semantics; replay preserves original branch identity without recomputing inheritance |
| Project create/patch name/description; conversation create/patch title; either branch title | String schemas permit U+0000; T11 previously turned its storage failure into 503 | Scoped request patterns and HTTP validator reject U+0000 with 422 before archive transaction/acceptance | Technically incompatible schema correction and corrected error classification; expressly approved in place |
| Other valid Unicode, newline/carriage return/tab; existing field null/omission rules | Permitted subject to field limits | Preserved exactly subject to the same limits | No sanitization, replacement, normalization or broad control-character ban |
| POST projects/conversations/branches replay after retained identity expiry | These POST response declarations omit 410; error catalog already defines operation_expired | Typed 410 declared and produced; evidence retained, no replacement resource | Explicitly approved creation-replay response correction |
| New-conversation null/omitted title | Explicit null invalid; omission permitted | Explicit null remains invalid; omission resolves to New conversation in the domain service | Existing owner-approved semantics; no new request field |
| Summary/detail/history/SSE wire shapes, owner scope, fences, retention and database roles | Canonical shared definitions and invariants | Preserved | No relaxation of security, retention, deletion, conformance or acceptance gates |

The executable schema comparison used the actual
`git show d447ebe532fdef6571b377285e004abee3889d7d:contracts/openapi.yaml`
and the candidate OpenAPI with Draft 2020-12 validation. Both advertise 1.0.0;
empty/201-character branch titles and a U+0000 project name change from valid to
invalid, while the valid Unicode/control-text control remains valid. The eight
request-field regressions also cover null/omission, controls and literal escaped
text. Version selection is the owner's disposition above, not an automated
semantic-version inference.

## Producers, consumers, fixtures and downstream obligations

| Boundary | Reconciliation and responsibility |
|---|---|
| Current Python T11 producer | ArchiveHTTP rejects U+0000 before its archive transaction. Unit tests spy on transaction entry; real HTTP/PostgreSQL tests cover every project create/patch and conversation create/patch/branch text field, no domain/ledger changes, exact valid text and safe reuse of a rejected creation key. Genuine database failures remain 503. Domain title and replay rules are unchanged. |
| Canonical agreement | Patterns are scoped to the eight affected request properties, without changing shared string anchors for unrelated auth/message/run contracts. The Unicode/control-text fixture, fixture index and raw-byte manifest are reconciled; title and 410 schema/producer tests remain required. VERSION, OpenAPI info.version, error-catalog version and manifest contract_version all remain 1.0.0. SSE event_version remains 1. |
| Existing contract harness and mocks | Root schema/fixture/protocol tests consume the single canonical contracts directory. The R1 negative/positive schema tests verify the changed accepted text set; no separate contract copy or compatibility stub is created. |
| T20/T28 producer/client conformance | Verify actual generated schemas and client agreement against the newly approved commit/manifest when accepted. Their full generated-schema/consumer gate is not claimed complete by T11. |
| CLI-03 and CLI-05 | Future typed transport/resource implementation must use the accepted canonical baseline, apply branch-title limits and permitted text, and handle canonical 422/410 errors. No independently released CLI implementation was found in the audit below. No CLI task is started or changed here. |
| T23 and CLI-07 recovery | Preserve accepted-operation identity and expiry/no-replacement behavior. Public project_create lookup/identity remains a separately documented contract decision required before T23; this exception adds no recovery endpoint or lookup payload. |

No changes to applied migrations, grants, dependencies, CI enforcement or task
ownership are part of this correction.

## Released-consumer dependency verification

Audit performed 2026-12-05 before publishing the correction:

- GitHub Releases API for zimmerj271/mimir returned an empty list, as did the Tags
  API and `git ls-remote origin 'refs/tags/*'`.
- Repository metadata reported zero forks. The connected owner-repository
  inventory contained no separate Mimir consumer repository.
- The canonical CLI tree contains design documents/task briefs; no go.mod,
  executable implementation or client package manifest is present. The repository
  has no client-release/publish workflow; Bootstrap runs quality gates.
- The repository's release-validation record defines a distinct human release
  checkpoint and contains no accepted initial public-release evidence.

No independently released consumer dependency on the superseded development
baseline was found in these project, release and connected-repository checks.
The owner explicitly classifies these as corrections during implementation,
before first approved public release. If such a released dependency is identified,
escalate its compatibility requirements before adopting the correction.

## Governance retained

The [canonical version policy](../../contracts/README.md),
[implementation sequence](../governance/IMPLEMENTATION_SEQUENCE.md) and
[release gate](../../RELEASE_VALIDATION.md) distinguish development freeze from
first approved public release. Each pre-release correction still needs explicit
behavior and compatibility authorization, a baseline diff, affected-boundary
reconciliation, released-consumer verification, consistent artifacts/checksums,
independent review, required validation and explicit human merge approval.
Strict semantic versioning and API migration requirements apply following the
first approved public release of Mimir v1. This policy authorizes no autonomous
contract changes, merge, release or successor task.
