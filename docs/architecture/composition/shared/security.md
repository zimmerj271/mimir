# 8 — Security and trust architecture

**Status:** Consolidation including owner-reaffirmed Section 8 policies SEC-01–04 (temporary review labels, not canonical IDs).
**Governing:** SYS-FR-001–013, 032–043, 049–062, 066, 076, 101–102, 129–135, 143, 146–147; SYS-QA-072–090; SYS-CON-003–007, 012, 017; D01-11, 13, 22, 45–51, 66, 73, 85.

## 8.1–8.3 Trust and threats

| Boundary / asset | Required protection and evidence |
|---|---|
| Client to backend | Loopback is network restriction, not authentication. Deny unauthorized, cross-user, guessed identifiers and cursors; validate untrusted input and bounded resource use. |
| Trusted host/operator vs ordinary user | Host and unrestricted host admin are trusted environmental assumptions; application administrator is separately restricted/least privilege, not implicit user impersonation. Verify maintenance authority separation. |
| Canonical persistence | Transaction-scoped owner identity, least privilege, database-level owner isolation/RLS, deny missing scope and pooled scope contamination; test real database and adversarial IDs. |
| Managed-memory provider / semantic storage | Authorize every operation, validate owner and available reliable provenance; fail closed on uncertainty; verify provider isolation including concurrent users and failure cases. |
| Local or remote inference | External model does not gain authorization authority. Transmit only authorized owner/workload content and necessary instructions, protect remote transport, never silently switch credentials/providers/billing. |
| Operational diagnostic and backup data | Protect secrets and user contents; no raw prompt/history/memory/credential exposure in routine diagnostics, scoped diagnostic access, bounded retention and encrypted protected recovery. |

Prompt injection, model-generated text and external data cannot bypass authoritative authorization. Distinguish instruction authority from untrusted data; no V1 agent tool execution. Host compromise is outside guaranteed defense; do not imply an unrestricted host administrator cannot read infrastructure state.

## 8.4–8.6 Identity and authorization

- Local owner-specific Mimir username/password authentication is independent of provider connections. Protect password verifiers and persistent opaque server-controlled sessions; exact cryptographic configuration and renewal eligibility are downstream selections. Historical Argon2id and hashed opaque bearers are prior design inputs; establish precise implementation in the relevant authorized design artifact; do not assume a new approved choice.
- SEC-01 preserves 30-day idle and 90-day absolute session limits as defaults and maxima; deployment may shorten, not user override. Revoke sessions on supported account/password events; reactivation requires fresh authentication.
- SEC-02 restricts privileged maintenance to a local OS-authenticated administrative interface. Resource ownership never confers administrator privileges. Define restricted enforcement interface and exact roles downstream.
- Default deny with authoritative resource-owner checks, least-privilege persistence and explicit user/operation scope. Local loopback does not bypass user authorization. Treat provider identity and entitlement as independent.

## 8.7–8.10 Data protection, credentials and external/AI trust

Protect durable data with approved host-managed storage protection; encrypted backups exclude decryption secrets. SEC-03 separates recoverable provider-credential encryption keys from PostgreSQL and backups containing those credentials; establish secured provisioning, rotation, recovery and key custody in the applicable security design and contract artifacts. Deployment secrets separate from individual remote provider credentials; avoid credential leakage in logs, status/output and backups. Restore invalidates pre-restore sessions, verifies account state, and requires provider reauthorization or validation before dispatch.

SEC-04 requires independently authorized model workload use (chat, memory generation, embedding generation). Configuring one does not authorize another. Ongoing explicitly configured permission does not require per-call confirmations, but provider authorization and account/deployment restrictions are checked at execution. This does not authorize remote embeddings as V1 functionality; local embedding direction remains, and any external workload capability must have approved support/feasibility. Fully local mode is enforceable for one owner and as a deployment-wide restriction: do not transmit the affected owner’s user content to remote model services or initiate remote model calls on their behalf. Other users in a permitted hybrid deployment retain only their own explicitly authorized remote capability. A supported all-local deployment operates offline after provisioning. Remote subscription route is conditional on official support, user entitlement and capability validation. Do not bypass billing/authorization limits.

Architecture acceptance must demonstrate tenant isolation, reauthorization, least privilege, admin separation, safe restore, secret redaction, authorized remote model destinations, absence of remote model calls/content transfer for local-only owners, offline all-local operating capability and injection-boundary resistance. Exact password hashing parameters, key storage mechanisms, admin routine permissions, transport schemas, threat-test implementation and future web-client protections belong downstream.
