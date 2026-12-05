# T12 owner-approved development compatibility correction

On 2026-12-05 the owner explicitly approved these behaviors and protected-artifact
updates, retaining **1.0.0** and **/api/v1** under the existing pre-release policy.
This approval authorizes a candidate implementation, not review acceptance, merge
or release. Independent review and affirmative human merge approval remain required.

The baseline is latest merged main `bd8670790e13f22b15a3074670f3948e5e05fd15`
(T11 PR #14), with raw contracts/manifest.json SHA-256
`fc2ff7536077640650339ea39b6adeecad4e0345f5e444d487ef28384151db95`.
The submitted T12 commit and new manifest checksum are recorded in its PR.

| Surface | Approved prior baseline | T12 correction and observable effect |
|---|---|---|
| MessageContent.text | General shared string schema permits NUL and unpaired surrogates; PostgreSQL text cannot represent them | Scoped pattern rejects NUL/surrogates; reusable scalar/UTF-8 validation returns 422 before persistence. Technically incompatible restriction, expressly approved in place |
| StandaloneSubmit.prompt | Scalar restriction absent | Same scoped schema restriction, binding future T21/T22 producers without implementing them |
| Unicode and byte limit | UTF-8 maximum 1,048,576 bytes | Preserve non-ASCII, combining sequences, controls and whitespace exactly. Valid encoded overflow remains 413, never silent truncation or generic 422 |
| Message POST retained expired evidence | No declared 410 response | Matching expired evidence returns 410; mismatch remains 409 before stale-version rejection. No replacement, retention restart or evidence mutation |
| Optional model_config_id | Omission permitted; acceptance selection unspecified | Owner separately approved injected default/enabled IDs, omitted default resolution, explicit invalid/unknown/disabled 422, startup configuration failure and replay before selection |

No shared YAML string anchor is restricted. Auth/profile/model identifier schemas,
SSE schemas, unrelated request fields, migrations, dependencies, database storage,
retention intervals, deletion policy and task ownership remain unchanged. Existing
AcceptedRun returns original run/message/version identities; the tuple of owner,
message_submit and Idempotency-Key is the accepted recovery identity. No new public payload field,
operation endpoint or provider call is added.

## Producer, consumer and downstream reconciliation

- T12 FastAPI producer uses the reusable canonical text policy and one short
  PostgreSQL transaction with owner scope, current visibility, locks, CAS and the
  existing ledger. Tests verify real UTF8 encoding, exact content/hash, rejection
  without side effects, concurrent requests, rollback and replay/expiry precedence.
- Canonical positive Unicode and expiry-error fixtures, negative scalar/boundary
  tests, fixture index and raw-byte manifest are reconciled. Tests verify unrelated
  shared strings remain unchanged. All version-bearing artifacts stay 1.0.0.
- T16 assistant finalization and T21/T22 standalone input/result implementation must
  reuse scalar/UTF-8 validation; this PR does not implement inference or finalization.
- T20/T28 retain cumulative generated-schema/client conformance. CLI-03/07/08/10/14/15
  must consume the corrected contract, handle 422/413/410 and preserve metadata-only
  recovery without automatic replay after ambiguous acknowledgment. T23 retains
  operation lookup/cleanup and unresolved retention; no perpetual guarantee exists
  after all retained evidence is purged. Existing project lookup gap remains T23's
  prerequisite, outside T12.

## Released-consumer verification

The 2026-12-05 GitHub Releases and Tags API audit returned zero releases/tags;
repository metadata reported zero forks. The CLI still has no go.mod or executable
consumer, and no first-public-release acceptance is recorded. No independently
released consumer dependency on the superseded baseline was found in these
available project checks. If one is identified, escalate before adoption. This
explicit pre-release exception grants no general waiver of future version policy.
