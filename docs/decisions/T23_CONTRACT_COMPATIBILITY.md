# T23 operation recovery development compatibility

The owner explicitly approved the public project recovery shape and retained
development contract `1.0.0` and `/api/v1` under the pre-release policy.
The approved base is T22, commit
`6784e2ba7c0ff3024ec461427defd4f9fec4dd78`, with contract manifest SHA-256
`5106567d920112e873e8aef4703b5e106db498ac457c62a6ff03279972cca064`.
The PR records the submitted SHA and regenerated checksum.

| Surface | T22 baseline | T23 candidate |
|---|---|---|
| Lookup path parameter | Four operation types | Adds `project_create` |
| 200 lookup | One closed response with status, acceptance time, run and conversation IDs | Two closed shapes. The new `project_create` variant requires non-null `project_id`, null run and conversation IDs and `accepted` status. The four existing types keep their original body keys and fields. |
| Lookup errors | 404 unknown, 410 expired | Same codes. Visibility checks precede expiration disclosure. Unknown or inaccessible operations use indistinguishable 404 responses. |

A client with an exhaustive match on operation type needs to handle the new
variant when it asks for project recovery. Existing requests keep their receipt
shape and the original submit routes and replay ordering. CLI-03 can generate
against the updated schema, CLI-07 can use the metadata-only recovery shape, and
T28 owns the cumulative client-integration checks. No automatic resubmission
follows an ambiguous acknowledgment or an unknown lookup.

The repository is still a development baseline. It contains no Go executable
consumer or first-public-release acceptance. The PR records the release, tag and
fork inventory used for compatibility review.
