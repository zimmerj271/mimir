# Canonical shared API contract (monorepo)

`/contracts` is the single backend-owned wire contract used by independent Python
and Go builds. S01's 1.0.0 baseline was approved and merged in
[PR #11](https://github.com/zimmerj271/mimir/pull/11), commit
`0f5998349f81f0b8a4d77cd46e7e376264df3392`. Proposed changes to that baseline
remain **candidates pending independent review and explicit human approval**.
The contract is not FastAPI-generated or runtime-conformant merely
because validation passes. The approved semantics are in
[FINAL_V1](../docs/decisions/FINAL_V1.md), [state machines](../STATE_MACHINES.md),
[HTTP semantics](HTTP_SEMANTICS.md), and [SSE protocol](SSE_PROTOCOL.md).

## Reproduce validation

Use Python 3.14.7 and local uv >=0.13.4,<0.14.0. CI and the digest-pinned
container use exactly uv 0.13.9. From the repository root:

```sh
cd backend
uv sync --locked --all-groups
uv lock --check
cd ..
make contract-check
make check
```

Initial locked installation needs PyPI access or a compatible populated uv cache.
After installation, `make contract-check` uses `uv run --offline --locked` and
requires no network or running application/service. Validation is read-only: it
never repairs artifacts, refreshes hashes, or approves a baseline. All files under
`contracts/` except the manifest itself are governed; symlinks and escaped paths
are forbidden. Hashes are SHA-256 of raw bytes, including whitespace/newlines.
The manifest cannot hash itself. Fixture membership and schema mappings are
explicit in [fixtures/index.json](fixtures/index.json).

Deliberate maintenance, followed by diff review and validation:

```sh
cd backend
uv run --offline --locked python ../scripts/update_contract_manifest.py
```

## Version and approval

`VERSION`, OpenAPI `info.version`, error-catalog version and manifest
`contract_version` must agree: initial candidate `1.0.0`. SSE `event_version: 1`
is the major event protocol discriminator, not a separate semver release.
`GET /api/v1/meta` discovers `contract_version` and `compatible_range` without
authentication or sensitive diagnostics. Application/package versions are independent.

The approved frozen predecessor is the reviewed S01 commit and its manifest,
with human approval recorded in PR #11. A proposed amendment's manifest status
stays `candidate_pending_human_approval`; checks do not turn the amendment into
approval or reopen the predecessor's acceptance. An approved amendment is
identified by its reviewed merged Git commit and manifest, with human approval
recorded in its PR.
Once frozen, consumers use those canonical files at the approved commit; never
maintain independent contract copies in backend or CLI.

### Development freeze and first public release

S01 freezes an approved **development** contract; it does not constitute the first
approved public release of Mimir v1. Identify each exact development baseline by
its approved Git commit and contract manifest, rather than version 1.0.0 alone.

Before initial public release acceptance, an explicitly owner-approved correction
may retain version `1.0.0`, including a technically backward-incompatible
correction. This is not permission for autonomous contract changes. Each correction
still requires explicit owner authorization of both behavior and compatibility
disposition, a documented diff against the previously approved baseline, and
identification/reconciliation of affected producers, consumers, fixtures and
downstream obligations. Canonical version-bearing artifacts must agree and
manifest checksums must be updated. Verify released-consumer dependencies and
escalate if one requires the superseded baseline. Independent review, required
validation and explicit human merge approval remain mandatory.

The first public release requires the distinct human acceptance and recorded
release commit/manifest in [release validation](../RELEASE_VALIDATION.md).
Following that release, strict semantic versioning and API migration requirements
apply: breaking changes require an explicitly approved major-version/API migration;
compatible additions use a minor version; compatible corrections use a patch.
Each change still needs a scoped contract PR, compatibility diff, independent review and
human approval. No automated pass or regenerated manifest authorizes a change.
Version selection and approval remain human decisions; S01 does not claim an
automated semantic breaking-change classifier.

### T11-R2 approved compatibility disposition

On 2026-12-05 the owner acknowledged R2 as a valid compatibility finding and
explicitly approved correcting the initial development baseline in place at
`1.0.0`: 1–200-character explicit branch titles, applicable creation-replay
410 responses, and T11-R1's U+0000 rejection with 422 before persistence/acceptance.
Keep `/api/v1`; add no legacy compatibility layer. The
[decision, baseline hashes, compatibility diff and consumer audit](../docs/decisions/T11_CONTRACT_COMPATIBILITY.md)
identify the exact scope. This disposition does not declare the request sets
backward-compatible, approve the implementation diff, authorize merge or relax
future change gates.

The operation/source/acceptance audit and actual execution evidence are recorded
in [the S01 review packet](../docs/verification/S01.md). Contract harness results
verify the agreement only. Actual FastAPI producer conformance belongs to T20/T28;
Go transport/consumer conformance belongs to CLI-03 and later integration gates.

### T12 approved compatibility disposition

The owner explicitly approved canonical scalar Unicode text excluding U+0000,
strict UTF-8 with exact character preservation, unchanged byte limits and 422/413
classification, message-submit retained-evidence expiry with 410, and deployment
model selection in T12. Retain 1.0.0 and /api/v1 under the pre-release policy.
See [the approved baseline, observable diff and downstream obligations](../docs/decisions/T12_CONTRACT_COMPATIBILITY.md).
Protected updates are scoped; no shared string-anchor restriction, migration,
dependency, provider call or successor implementation is authorized.
