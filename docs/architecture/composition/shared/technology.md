# 9 — Technology architecture

**Status:** Consolidation and explicit feasibility register; not a new owner selection. Governing: D01-10–14, 17, 23–24, 52–59, 68–78, 79–89; SYS-QA-102, 108–114, 158–174; SYS-CON-002–008, 018–019.

## 9.1–9.12 Technology roles, rationale and evidence

| Role / baseline | Status and rationale | Required outcomes and boundaries |
|---|---|---|
| Python backend | December reaffirmed; leverages provider ecosystem and composable backend | One modular monolith, compatible reproducible runtime/toolchain; established Python standards governed via ASEF. |
| FastAPI, uv, SQLAlchemy | Historical selected design; newer SAD reserved precise selections. Retain as leading baseline, not new mandatory choice absent reconciliation. | Canonical REST/SSE, typed validated configuration and controlled relational access; evaluate concrete compatible versions and documented implementation choices. |
| PostgreSQL 18 and Flyway SQL-only | Owner-approved historical design baseline, canonical relational guarantee; carry forward unless incompatible with approved newer requirement. | Durable authoritative transaction and RLS, schema evolution, real enforcement evidence; one relational store, no new broker. SQLAlchemy does not generate production DDL in historical baseline. |
| Mem0 | Initial provider explicitly approved D01-17, feasible integration required. | Provider-owned extraction/consolidation, durable state, owner isolation, provenance, read-only browse, semantic retrieval, ambiguous-write recovery and portability. No custom alternate memory engine. |
| Qdrant and Qwen3-Embedding-4B 2560-dimension dense cosine configuration | Historical selected baseline, exact technology/configuration subject to Section 2.5 explicit pinned validation and Section 9 review; no silent substitutions. | Compatible owned vector state, validated embedding identity and controlled migration; local embedding capability, bounded retrieval. |
| Ollama | Historical local-runtime baseline. | First-class local generation, fully local operation, platform-appropriate placement and verified actual hardware use if acceleration claimed. No mandatory OpenVINO V1 or speculative scheduler. |
| Remote models | At least one separately billed officially supported route required; preferred OpenAI subscription-backed route evaluated conditional on official entitlement/feasibility. Specific remote adapter selected after evidence; escalate infeasible subscription route under SYS-FR-034. | User-owned credentials, supported capability, no automatic paid/provider fallback. Independent model workload configuration; at least one separately authorized remote memory-generation route subject to Mem0 feasibility; escalate unsupported required outcome, local embeddings retained. |
| Docker Compose single host | Historical approved deployment baseline and D01-24 simplicity constraints; retain supported host placement. | Private dependencies, loopback ingress, pinned compatible versions, persistent protected storage. No Kubernetes, distributed hosting, new queue service or obligatory monitoring platform. |

Replace independently through validated provider boundary: model inference versus managed memory versus embedding configuration; compatibility and actual persistent state migration required. Compatible version constraints and supported combinations are established by test evidence, not claimed today. Historical exact package mechanisms may be chosen in downstream design under approved change control if consistent; do not infer requirements from old source code.

## Feasibility acceptance before claiming capability

- Official supported subscription-backed integration and alternative billable provider; prove supported authorization, connection lifecycle, user entitlement isolation, no implicit fallback and independent workload selection. Paid invocation requires explicit authorization.
- Mem0/Qdrant compatible pinned configuration: prove fully local behavior, user isolation, retrieval/browse, provenance, semantic extraction/correction, ordered mutation/reconciliation, controlled enumeration and coherent backup/restore. Validate at least one independently authorized remote memory-generation route, including per-owner configuration and credential isolation in competing jobs; if infeasible, escalate the required outcome for owner review (SYS-FR-042, SYS-FR-071). Report incompatibility rather than weakening isolation or adding an alternate memory implementation.
- Validate model/embedding profile and hardware resource fit, dependency versions and migration, compatibility on supported platform configurations.
- Technology change that affects approved architecture, trust, cost, persistence, scope or compatibility requires explicit material-delta decision with rationale and evidence. Routine compatible selections belong to downstream design and ASEF, not repeated owner review.

## V1 delivery and possible later extensions (D01-24)

| Concern | V1 delivery/validation | Later extension boundary (not committed) |
|---|---|---|
| Backend / persistence | Python modular monolith; PostgreSQL durability and scoped relational access; supported dependencies and migrations. | Internal realization may evolve within approved interfaces and persistence guarantees. |
| Inference / memory | Independently replaceable inference providers and initial Mem0 provider, with capability, provenance, isolation and authorized routing validated. | Additional providers or a future Mimir-owned memory implementation only through separately approved scope and validated migration. |
| Embedding / vector state | Local embedding capability and compatible, protected provider-managed vector state; validate the selected configuration. | New embedding/vector configuration only through controlled compatibility and state migration. |
| Deployment | Supported single-host local deployment; private dependencies and verified lifecycle, including protected recovery. | Remote serving or distributed orchestration requires future architectural approval; no V1 Kubernetes or speculative infrastructure. |
