# Client interaction

**Primary:** SYS-FR-104–121 (§2.7). **Shared:** integration, security, conformance; SYS-QA-002, 006–007, 028, 036, 047, 057, 084, 115–116, 129; SYS-CON-003, 006, 020. Collaborates identity, conversations, inference, execution, memory and lifecycle.
**Authority:** Canonical versioned provider-neutral backend public interface, representation and error semantics; domain owners retain authorization and business rules. Future CLI/TUI/web implementations not in current backend delivery.
## Required outcomes
- Authenticated loopback REST/SSE contract; compatibility metadata independent of application release, pinned versioned OpenAPI/SSE and exact schema/semantics owned by downstream contracts. Provide approved resource operations, bounded deterministic lookup and complete canonical history, resumption, model/provider selection and read-only memory browse without direct internal dependency access.
- Explicit target context (conversation/project/standalone) and validation; project-associated initiation as approved. Client selection state belongs to client; backend doesn't silently redirect or change association. Preserve text content/trust boundaries, explicit oversized/invalid outcome.
- Operation recovery, authoritative run inspection, cancellation, snapshot/live attachment and typed actionable errors/concurrency conflicts. Observer disconnect doesn't cancel; provisional versus canonical distinguished. Public interface doesn't introduce excluded destructive endpoints.
## Boundary and failure behavior
Enforce authorization at domain boundary; transport translation must not duplicate policy or expose sensitive existence/credentials/provider details. No persistent replay promise beyond approved recovery; exact paths, status codes, schema limits and SSE event representation are downstream canonical contract work. No CLI-specific keybinding, stdout or browser transport implementation scope.
## Acceptance
Contract schema and compatibility/version discovery, error/validation cases and owner isolation, deterministic paging and complete history, target mismatch, selected provider, memory browse, retries vs ambiguous recovery, stream gap/overflow/reattach and authoritative terminal result.
