# Identity and access

**Primary:** SYS-FR-001–013 (§2.1; 012 deferred). **Shared:** security, data, integration; SYS-QA-056, 072–082, 087–090; SYS-CON-005–007, 009, 011. Read reviewed identity policies and §8 draft for session/administrator decisions.
**Authority:** Account identity/status, credential/session lifecycle, user-owned external credential authorization. Admin creates/disables through restricted interfaces; execution enforces dispatch control. Does not own run status, archive, memory or deployment-wide capability policy.
## Required outcomes
- Distinct stable user identity remains independent of mutable profile, provider identity and entitlement; default-deny owner isolation enforced for every protected operation.
- Authorized private account provisioning (no public registration); local authentication, valid persistent sessions across ordinary restarts, bounded renewal and independently revocable sessions. Password change/reset invalidates prior sessions. Reaffirmed idle/absolute defaults and maxima 30/90 days; deployment may reduce, no individual override.
- Account disablement revokes sessions and blocks new activity; coordinate execution reconciliation without deleting user state. Reactivation requires fresh authentication; permanent account deletion deferred.
- Identity owns user-owned credentials and association with Mimir user. Remote authorization separate from Mimir authentication, independent per workload and protected at rest and transport; provider removal does not change user identity or canonical ownership.
## Boundary and failure behavior
Reject missing, invalid, stale and cross-owner authority without leaking private existence. Admin privileges do not imply user data access. Restored credentials/sessions require the lifecycle validation policy. Coordinate inference and execution on credential removal/revocation rather than replacing provider or account ownership. Exact credential encryption, session hashing, operator realization, expiration checks and data schema delegated within approved policy.
## Acceptance
Demonstrate owner isolation including pooled persistence and provider scope, session lifetime/renewal and logout, independent sessions, disable/reactivation and password changes, admin authorization, encrypted credential custody, revalidation and restore rejection of stale sessions. Read canonical verification in each affected requirement.
