# T19 development contract compatibility

On 2026-12-14 the owner approved the run status and cancellation response
corrections and explicitly approved retaining pre-release development contract
`1.0.0` and `/api/v1`. The
[development compatibility policy](../../contracts/README.md) governs this
candidate and the first public release.

T19 branches from the last approved contract change, T18 at
`fbdaed95d7b22e76b529b3124e533fb7e25da4bc`. The prior
`contracts/manifest.json` SHA-256 is
`122b554ef659748b74cdbf5ec1aaf8d975a74f8bc84e1366e8670a2591506394`.
The T19 PR records the submitted SHA and regenerated manifest checksum.

| Surface | Prior baseline | Owner-approved T19 correction |
|---|---|---|
| `getRun` 422 and `cancelRun` 422 | Both paths required UUIDs. GET did not declare 422, and POST declared a generic 422. | A malformed UUID returns canonical `422 invalid_request` following authentication, transport validation and applicable browser checks. |
| Run status and cancellation 404 | Both operations declared generic 404. | The same canonical 404 conceals absent, foreign-owner, fenced, otherwise inaccessible and expired standalone runs. A retained standalone result becomes inaccessible at the expiry boundary before any artifact cleanup. |
| `cancelRun` 409 and 429 | OpenAPI declared both responses without a cancel conflict or throttle policy. | Remove both entries. The unchanged canonical Run is returned with 200 for terminal outcomes and 202 for a durably accepted nonterminal cancellation request under S01-CANCEL. |

FastAPI status and cancellation adapters, canonical HTTP semantics, OpenAPI,
visibility fixtures, and the offline checker cover the corrected response sets.
The contract tests reject the prior sets and validate fixture agreement. Backend
HTTP and PostgreSQL tests independently exercise actual producer behavior.
The shared Run and Error schemas, error catalog, SSE events, other operation
response sets, separate operation-ledger expiry and retention policies are
preserved.

CLI-03 client generation or verification consumes the revised REST response
sets. CLI-14 and CLI-15 use the typed status and cancellation outcomes for
recovery. Any consumer generated from the earlier baseline needs updated
response expectations. T20/T27/T28 retain their conformance obligations.
Later web clients use the same shared contract.

For the released-consumer audit, the GitHub API listed zero releases, tags and
forks on the canonical repository. Remote Git advertised zero tags. The owner
repository listing contained only the canonical repository with Mimir in its
name. The approved base contains CLI design briefs without a Go module or Go
implementation, and contains no consumer release workflow or recorded first
public v1 acceptance. These sources identified no independently released
consumer depending on the previous response sets.
