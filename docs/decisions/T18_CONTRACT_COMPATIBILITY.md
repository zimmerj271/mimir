# T18 development contract compatibility

On 2026-12-13 the owner approved the T18 subscription error correction and
explicitly approved retaining the pre-release development contract `1.0.0`
and `/api/v1`. The [development compatibility policy](../../contracts/README.md)
continues to govern the frozen contract and its first public release.

T18 branches from `98c2ddf9ada6e91ef9423c8dd53d531a363ad5d4`. The last approved
change to `contracts/` at that base was
`574c0d26302e29a9a82daeb17507340b375606ec` (T12). The prior
`contracts/manifest.json` SHA-256 is
`385121f8e34abeea5bf5636a212ef3b7bde1308f50cac0b1f8119adbed14c7c7`.
The submitted T18 SHA and its regenerated manifest checksum are recorded in
the T18 PR.

| Surface | Prior baseline | Owner-approved T18 correction |
|---|---|---|
| `subscribeRun` HTTP 404 and 410 | 404 was declared and the 410 entry described expired operation identity, which the run UUID path does not address. | A standalone result at or after expiry returns the canonical concealed 404. The 410 entry is removed from this operation. Clients expecting 410 on this route must update their typed conformance expectations. |
| `subscribeRun` HTTP 422 | The path schema required a UUID and had no 422 response entry. | The malformed UUID rejection is a documented canonical 422 following authentication and credential transport checks. |
| Other HTTP operations and SSE event payloads | Canonical v1.0.0. | Operation lookup and applicable submission-replay 410 responses, retention windows, error catalog, SSE schema and event version are preserved. |

The FastAPI T18 producer returns these errors before SSE headers. The canonical
[HTTP semantics](../../contracts/HTTP_SEMANTICS.md), OpenAPI, run-visibility
fixtures and manifest describe the same behavior. The offline contract checker
and the backend ASGI and PostgreSQL tests exercise the response agreement,
authorization ordering, and the difference between standalone expiry and
operation-ledger retention.

CLI-03 typed client generation or verification consumes the corrected response
set. CLI-14 and CLI-15 use the existing typed error and recovery behavior
without replaying an operation after an ambiguous outcome. T20/T27/T28 retain
their backend/client conformance responsibilities. Later web clients consume
the same shared schema.

For the released-consumer audit, the GitHub API listed zero releases, tags and
forks for the canonical repository, and remote Git advertised no tags. The
connected owner repository search found no separate Mimir consumer repository.
The approved base contains CLI plans and briefs without a Go module or Go
implementation, and no consumer release workflow or recorded first public v1
acceptance. No independently released consumer depending on the earlier
subscription response set was identified.
