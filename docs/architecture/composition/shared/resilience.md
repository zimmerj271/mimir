# 11 — Operational resilience and lifecycle

**Status:** Consolidation. Governing: SYS-FR-085–103, 122–155; SYS-QA-040–054, 069–071, 088–090, 141–157, 170–174; SYS-CON-007, 014–019; D01-28–32, 35–37, 68–78, 81–89.

## 11.1–11.5 Lifecycle, availability and recovery

On startup validate schema/configuration, authorization and dependency capability state; restore authoritative outcomes and reconcile uncertain work before affected execution resumes. Administration reports readiness; execution owns admission. On shutdown stop new dispatch/admission as applicable, durably settle or hold accepted work, fence stale owners, communicate interruption truthfully. Client loss does not cancel a run.

| Failure domain | Required service behavior |
|---|---|
| Canonical persistence unavailable or scope uncertain | Fail closed for affected canonical mutations/operations; no substitute canonical source, expose actionable capability failure. |
| Optional memory retrieval unavailable | Explicitly degraded inference when otherwise authorized and valid; successful empty memory retrieval is normal. |
| Memory ingestion unavailable/ambiguous | Preserve durable obligations, reconcile safely by owner and order; completed conversational turn remains committed. |
| Model unavailable or entitlement revoked | Explicit failure/nonadmission as appropriate; no automatic provider/credential/billing substitution or unsafe replay. |
| Runtime, client or stream interruption | Preserve accepted authority, recover current snapshot and status; interrupted/uncertain work must not become duplicate generation. |
| Resource contention/overload | Bounded capacity, explicit rejection/backpressure; preserve accepted obligations and independent eligible progress. |

Do not equate running process with ability to provide every capability. Exact recovery deadlines, supported workload scale and thresholds require Stage B characterization and owner-approved numerical acceptance; no invented service-level promises. Use controlled fault injection, real persistence and applicable real dependency scenarios.

## 11.6–11.7 Backup, restore and upgrades

Manual coordinated offline/quiescent on-demand backup only. Safely settle or hold operations, capture one protected version-compatible application/provider recovery point, include necessary runtime/reconciliation state; validate completeness/integrity and encrypted recovery. Require explicit authority before replacement of existing data and report potential loss after recovery point. Restoration validates canonical history/integrity, owner isolation, provider state, fresh account/session and provider authorization before admission. Reconcile old evidence against possible later side effects before dispatch; restored pending state does not prove nonexecution. Apply original expiry clocks. No required destructive purge fences (D01-25), no automatic backup scheduling or retention, no silent destructive upgrades. Verify actual restore, not only successful backup, and data-preserving upgrades/migration.

## 11.8–11.9 Monitoring and administration

Truthful layered health/status, structured correlated diagnostic metadata, resource/workload performance and provenance visibility, bounded retention/cardinality and audience-scoped access. Diagnostics must not become an independent authority or expose user content/credentials, and diagnostic outages must not corrupt operation. Approved Section 3.10 SYS-QA-141–157 is active, not an open approval. No mandatory synthetic production benchmark or monitoring service; selectable repository-owned evidence and authorized operator characterization distinct from passive metrics. Restricted local maintenance may inspect unresolved conditions, clean eligible artifacts and reconcile legitimately; not bypass owner checks or perform excluded destructive lifecycle operations.
