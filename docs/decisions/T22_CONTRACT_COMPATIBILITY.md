# T22 standalone submission development compatibility

The T22 owner decision retains contract `1.0.0` and `/api/v1` for this pre-release
correction. Independent review and affirmative human merge approval apply to the
candidate. The approved base is T21, commit
`aa3f114af96f7f5ff6fea3246bcaca93258c1e0b`, with raw `contracts/manifest.json`
SHA-256 `7e82a304c7c75625875049e4962924245e96cf2a61dcfa4230a733afcdf8bfbd`.
The submitted head and regenerated checksum are recorded in the T22 PR.

| Surface | Approved prior revision | T22 correction |
|---|---|---|
| `POST /api/v1/runs/standalone` 201 | Shared `AcceptedRun` with run, message and conversation-version fields | Closed `AcceptedStandaloneRun` with `run_id`, `kind: standalone` and `status: pending`. The receipt is stable on retained replay. The shared conversation receipt schema is unchanged. |
| Submit request | Frozen `StandaloneSubmit` already accepts only `prompt` and optional `model_config_id`. The older backend design describes an optional project ID. | Preserve the frozen request and align the API design. The project hint remains internal. |
| Submit error declarations | 404 and 429 are declared. No 410 is declared. | Drop the unused submit 404. New admissions at the owner cap return 429 `rate_limited`. Matching expired evidence returns 410 `operation_expired`. A fingerprint mismatch with retained evidence returns 409 `idempotency_key_conflict`. |

The correction changes the generated standalone receipt and HTTP error variants.
The FastAPI adapter, golden receipt and manifest use the same contract. Existing
GET, SSE, cancellation, conversation submission and operation lookup schemas
keep their prior wire shapes. The T21 admission and retention rules still govern
durable state. T23 owns operation lookup and ledger cleanup. CLI-03 should use
the amended canonical revision for the typed transport. CLI-07 and CLI-10 should
interpret the receipt and typed errors while using GET/SSE for live state and
retaining metadata-only recovery after a process crash. T28 verifies cross-client
compatibility.

## Released-consumer check

GitHub listed zero releases, zero forks and no remote Git tags. The owner’s
accessible repository listing identified only the canonical repository with
Mimir in the name. The approved base contains CLI design files without a Go
module or executable consumer, and no first-public-release acceptance is
recorded. These checks found no independently released consumer tied to the
superseded receipt or error variants.
