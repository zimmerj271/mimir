# Administration

**Primary:** SYS-FR-138–155 (§2.9). **Shared:** deployment, resilience, security, technology; SYS-QA-013–018, 041–046, 051–054, 080–087, 141–157, 158–174; SYS-CON-002–003, 007, 018–019. Collaborates identity, lifecycle, execution and provider owners.
**Authority:** Restricted operator interface, deployment configuration and allowed capabilities/resource limits, provisioning, readiness reporting, maintenance initiation and operational visibility. No implicit user-content access or bypass of a domain owner.
## Required outcomes
- Repeatable private single-host backend deployment with supported prerequisites/version validation, protected durable storage and secrets, reproducible configuration, controlled runtime/models provisioning. Preserve data on upgrade/removal; no silent destructive changes.
- Deployment administrator defines allowed model/provider capabilities and global constraints; user preferences cannot override. Authorize maintenance through local OS-authenticated restricted interface. Identity owns account status and user credentials; execution enforces dispatch; lifecycle coordinates retention/restore.
- Health and capability readiness distinct from process liveness; surface dependency failure impact without unnecessarily disabling unaffected operations. Structured privacy-preserving correlation, bounded lightweight operational metrics/diagnostics, truthful execution and memory freshness, no mandatory monitoring stack.
- Controlled service startup/shutdown and authorized reconciliation, eligible cleanup, coordinated encrypted backup/restoration/migration with documented recovery guidance. No scheduled synthetic production benchmarks or automated backup retention.
## Boundary and failure behavior
Fail safely for invalid deployment config, missing entitlement/capacity/isolated prerequisites, unsafe recovery or scope. Diagnostics expose only appropriately authorized metadata, not model prompts, memory contents or credentials. Platform profiles and exact operator/config/logging tooling belong downstream.
## Acceptance
Reproducible validated install, actual supported hardware/runtime configuration, protected network and storage, health/dependency failures and shutdown, user/admin authority separation, redacted bounded diagnostics, maintenance/backup restore and data-preserving upgrade evidence.
