# Mimir ASEF adoption contract

**Status:** Owner authorized adoption on 2027-01-02; MAINT-02 candidate pending independent review, CI, and explicit human merge approval. Core: 0.1.0-candidate, package revision 2. Adopted Python profile: python-oop 0.1.0, PY-OOP-01 through PY-OOP-12, mandatory for backend production code. Go CLI retains its existing language standards.

| Concern | Authoritative reference |
|---|---|
| System intent and approved design | [Root agent contract](../AGENTS.md), [final v1 decisions](../docs/decisions/FINAL_V1.md), [backend architecture](../backend/ARCHITECTURE.md), canonical `contracts/` and assigned approved task |
| Engineering profiles | [Python OOP](profiles/PYTHON_OOP.md); [existing Python standards](../backend/CODING_STANDARDS.md); [CLI instructions](../cli/AGENTS.md) |
| Authorized execution | One human-assigned outcome and feature/maintenance PR, least privilege, protected-artifact authorization, no auto-merge or successor task |
| Verification and acceptance | [Quality gates](../QUALITY_GATES.md), existing Make/CI checks and [PR evidence template](../PR_REVIEW_TEMPLATE.md); independent exact-revision review and explicit human approval before merge |

The current repository product baseline and contracts remain unchanged. The newer approved Mimir architectural decisions must be reconciled explicitly before authorizing affected product refactoring or changing contracts. Do not infer a package map from file names. Work from approved system intent; agents may choose internal design within authorized domain boundaries and standards.

## Task-focused execution

The producer uses [implementation guidance](IMPLEMENT.md). A separate context uses [independent review](REVIEW.md) plus applicable [code](reviews/CODE.md), [architecture](reviews/ARCHITECTURE.md) and [security](reviews/SECURITY.md) briefs. Assess all applicable risks in every PR; combine focus areas or delegate multiple independent reviews when warranted. Do not require a fixed specialist agent or a coordinator. Preserve existing reviewer severity/disposition rules, PR metadata validation, and protected merge boundaries. Named orchestration is opt-in, never an automatic requirement.

## Verification and migration boundary

- Existing locked uv, Ruff, strict mypy, pytest, contract, real DB/migration and CI checks remain as prescribed. Do not weaken existing gates.
- A new `backend/tests/test_package_layout.py` gate runs in the existing backend pytest suite. It prohibits any new Python source/stub path outside the exact tracked legacy root allowlist. No new packages are authorized in this transitional state. Deletions are allowed; independent architecture review must also prevent new structural debt in legacy modules. This is a no-regression layout gate, not full profile conformance.
- Before accepting further backend implementation, reconcile the approved architecture, define a responsibility-oriented package map, allowed dependency direction, narrowly justified root exceptions and migration sequence. Obtain human approval of significant domain boundaries; agents may propose internal decomposition. Keep application behavior, tenant isolation, public wire contracts, persisted migrations and provider semantics invariant unless separately authorized.
- Add Import Linter as a locked dev dependency (`uv add --group dev import-linter` in backend), configure contracts against the approved package map, integrate `uv run --locked lint-imports` into the native backend CI gate, and replace the temporary layout allowlist with a map-aware inventory check. Exercise both passing and deliberately violating cases in disposable fixtures. No Import Linter dependency, config or passing result is claimed by MAINT-02's initial candidate. Missing dependency rule coverage blocks acceptance of affected backend work.
- Treat existing flat code as staged debt; use behavior-preserving, reviewable migration PRs rather than a rewrite. Remove legacy exceptions as files move. Do not expand them without explicit authority.
- Validate this adoption in the real harness: instruction discovery, separate assessment, exact-head evidence, required-check failure and acceptance blocking, interrupted-work recovery. Any required unrun or inconclusive check remains blocked. Independent review and owner approval remain procedural human obligations; no new GitHub protection assumptions.

No changes to system behavior, dependencies, contracts, migrations, CI settings, application task assignments, or human decision authority are authorized by this initial adoption.
