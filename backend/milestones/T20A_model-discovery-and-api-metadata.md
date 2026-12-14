# T20A — Model discovery and API compatibility metadata

**Milestone:** M4 (backend client integration)

**Branch:** `feature/t20a-model-discovery-and-api-metadata`

**Dependencies:** T09, T13, T20

**Acceptance IDs:** API-01

**Status:** Approved assignment. Producer implementation and live verification are pending.

## Authorized scope

- Implement authenticated `listModels` against canonical OpenAPI. Expose the
  existing deployment-configured model registry through the approved public
  fields. Keep provider-native objects and internals outside the wire response.
  Use the existing registry as the only inventory.
- Implement unauthenticated `getApiMetadata` as canonical contract
  compatibility discovery. Use authoritative contract metadata for version and
  compatibility information, and keep sensitive diagnostics out of the result.

Follow the existing credential and transport policy. Keep the work limited
to these two operations. Escalate unresolved behavior, source-of-truth or public
schema questions before implementation. Any contract change needs separate
human authorization. T20A adds no inference provider, registry, schema version
or CLI code.

## Verification and handoff

Exercise both real FastAPI routes with the production composition. Compare
generated OpenAPI and actual responses with the canonical contract. Verify
authenticated model discovery and credential denials, deployed model metadata,
and public version discovery without sensitive fields. Record commands, exact
candidate SHA and results for cumulative T28 verification.

Follow [backend agent instructions](../AGENTS.md),
[quality gates](../../QUALITY_GATES.md) and the
[PR evidence template](../../PR_REVIEW_TEMPLATE.md). A fresh human assignment
is required before implementation, and independent review and explicit human
authorization are required before merge.
