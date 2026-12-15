# T20 development contract compatibility

On 2026-12-14 the owner authorized the scoped REST response declaration and
profile request corrections and expressly retained development contract
`1.0.0` and `/api/v1` for these changes. The
[development compatibility policy](../../contracts/README.md) applies.

The prior approved revision is T19 at
`f0aa16f38ac2d8f6401e3c1a2ba36c5d700c9713`, with
`contracts/manifest.json` SHA-256
`39372c89d52b360b595bcda1766e2d9b7678de5a14fab4f604442673dd1e883e`.
The T20 PR records the submitted commit and regenerated checksum.

## Disposition of affected responses

The response correction applies to the listed operations. Approved auth outcomes
for missing, invalid, expired and revoked credentials are preserved. The entry
in the [API design](../../backend/API_CONTRACT.md) describes 429 as applicable.
No approved operation-specific trigger, admission policy or later owning task
was found for the nine implemented routes below. The
[T08 password work cap](../../backend/README.md) bounds simultaneous work and
waits for capacity. It supplies no HTTP rate-limit response. The
[shared error catalog](../../contracts/errors.json) continues to define
`rate_limited` at 429.

| Operation | Status | Disposition and producer evidence |
|---|---|---|
| `getProject` | 422 | Declare existing `invalid_request` after successful credential and transport checks. Valid inaccessible UUIDs receive concealed 404. |
| `getConversation` | 422 | Declare existing `invalid_request` after successful credential and transport checks. Valid inaccessible UUIDs receive concealed 404. |
| `login` | 429 | Remove. The guard and login service have no admission rejection, and the password worker cap waits. |
| `logout` | 429 | Remove. The guarded revocation path has no admission policy. |
| `patchMe` | 429 | Remove. The guarded profile update has transport, validation and storage outcomes without admission rejection. |
| `createProject` | 429 | Remove. Project creation handles tenant visibility, storage and idempotency outcomes without admission rejection. |
| `patchProject` | 429 | Remove. The owner-scoped project update has no admission policy. |
| `createConversation` | 429 | Remove. Conversation creation handles tenant visibility, storage and idempotency outcomes without admission rejection. |
| `patchConversation` | 429 | Remove. The expected-version check can produce its existing 409. There is no admission policy. |
| `createBranch` | 429 | Remove. Branch validation, locking, version and idempotency checks produce their existing errors without admission rejection. |
| `submitMessage` | 429 | Remove from both the canonical operation and FastAPI metadata. Submission acceptance checks pending runs, versions, byte limits and replay. None of those conditions emits 429. |
| `getSession` | 404 | Remove. The guard handles missing or invalid session identity through canonical 401, and the handler returns metadata from the validated session. |
| `logout` | 404 | Remove. Authentication denial is 401, and a revocation race after successful authentication follows the idempotent 204 path. |
| `logout` | 409 | Remove. The revocation path has no conflict branch. Competing revocation follows the same idempotent outcome. |
| `logout` | 422 | Remove. Logout takes no request body or validated path/query parameter. Authentication and browser transport failures retain their typed outcomes. |
| `patchMe` | 409 | Remove. The profile patch has no version, idempotency or conflict branch. |
| `patchProject` | 409 | Remove. Owner-scoped patching has no version or conflict branch. Idempotent project creation retains its independently emitted 409. |

Deferred `deleteProject` and `deleteConversation` (T36) and
`submitStandalone` (T22) retain their existing declarations, including 429.
All three declarations receive offline schema coverage. Live verification
remains with the assigned tasks. The respective tasks still need approved
producer semantics for an HTTP 429 trigger before implementing that outcome.
The project-delete assignment leaves its conflict policy for separate owner
approval.

The [ASGI and producer tests](../../backend/tests/test_api_conformance.py) probe
authenticated malformed reads and assert exact response sets across the 19
registered operations. The
[contract regression tests](../../tests/contracts/test_t20.py) guard the scoped
response sets against the previous unsupported declarations.

## Profile nullability and encoded-byte semantics

The original `UserPatch.display_name` schema references the shared text anchor
for its string branch. The anchor explicitly documents the 1,048,576 encoded
UTF-8 byte maximum and no silent truncation, with `maxLength` adding a
character bound. The correction keeps that branch and its null alternative.
It adds the NUL prohibition to this request property, leaving the shared text
anchor, response fields and other operations intact.

Before remediation, the independent PostgreSQL probe found that a schema-valid
display name with NUL returned redacted `503 dependency_unavailable`, with the
stored value unchanged. The corrected handler checks credential and transport
policy without renewal for this invalid input and returns
`422 invalid_request` before session or profile mutation. The existing
multibyte input over 1,048,576 bytes can satisfy the schema character bound and
returns the intended 422. The tests verify valid multibyte names, exact and
over-limit byte boundaries, omission, explicit null, typed errors and unchanged
persisted state on rejection.

## Released-consumer audit

GitHub listed zero releases, tags and forks, and remote Git advertised no tags.
The connected owner repository listing found only the canonical repository with
Mimir in its name. The approved base has CLI design briefs and a Bootstrap CI
workflow, with no Go module, consumer release workflow or recorded first public
v1 acceptance. No independently released consumer of the previous declarations
was identified.

The pre-release amendment removes generated response variants without runtime
producers, adds two documented 422 paths and rejects NUL as invalid profile input
instead of a dependency failure. Older templates may need their typed response
sets refreshed. CLI-03 should generate or verify against the amended canonical
revision, and T28 retains cross-component evidence. Profile clients can reject
NUL locally and preserve the existing byte-bound, omission and null rules.
Independent review and explicit human merge approval remain required.
