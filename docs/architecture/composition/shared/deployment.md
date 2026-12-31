# 10 — Deployment architecture

**Status:** Consolidation. Governing: SYS-FR-138–150; SYS-QA-013–025, 026–039, 158–174; SYS-CON-002–003, 018–019; D01-22–24, 57–59, 79–89.

## 10.1–10.5 Supported environment and topology

Private self-hosted single-host Linux/macOS backend; precise platform/runtime matrix must be validated. Reference Compose topology supports durable PostgreSQL and provider-owned persistent state, model runtime and required embedding workload, controlled migrations and backend modular monolith. Host-managed local runtime is an acceptable historical profile where required for supported acceleration. Logical subsystems are not separate services. Public binding remains loopback only; databases/provider internals private to the deployment, authorized remote egress conditional on workload. A fully local supported deployment can operate after provisioning without network model calls.

```mermaid
flowchart LR
 U[Local user / future client] -->|Loopback REST/SSE| M[Mimir backend]
 O[Restricted local operator] -->|Maintenance| M
 M -->|Owner scoped| P[(PostgreSQL canonical state)]
 M -->|Memory port| MM[Mem0 managed memory]
 MM -->|Protected provider state| V[(Vector / provider storage)]
 M -->|Local inference port| L[Local model runtime]
 MM -->|Configured local workloads| L
 M -->|Authorized remote inference only| R[Remote provider]
 MM -.->|Only explicitly authorized and supported| R
```

This is a logical/physical boundary sketch, not a claim that Mem0 must run as an independent process. Model profiles and direct provider integration placement remain downstream, constrained by authorizations and provider responsibilities. PostgreSQL and memory state have protected persistent storage, survive restart and data-preserving lifecycle operations. Required backup protects both stores and relevant state.

## 10.6–10.10 Resources, configuration and lifecycle

Bound resource consumption and admission by host/workload/provider capacity; prefer interactive progress while preserving durable background progress. Verify actual acceleration instead of reporting detection alone; no mandatory GPU/NPU use, no speculative GPU service. Pin supported dependency combinations, validate environment and typed configuration before affected capability readiness. Deployment secrets segregated; local runtime and models provisioned deliberately. CPU/memory/storage and independent workload profiles need evidence before setting final numerical budgets.

Authorized installation, upgrades and removal preserve durable data. Repeatable deployment validates prereqs and compatibility, exposes actionable failure; no silent destructive schema/major-version upgrade or automatic backup retention scheduler. Restrict service and maintenance exposure, isolated dependency access and protected configuration/volumes. Backend-first supersedes historical complete client installation bundle. Verification: supported-host matrix, reproducible setup, data persistence through lifecycle, actual acceleration if claimed, local-only network checks, resource saturation and readiness.
