# Python OOP profile — adoption and enforcement
**Companion guidance (not normative project architecture).** Use only if the owner adopts [Python OOP 0.1.0](PYTHON_OOP.md) or an approved successor.

## 1. Adopt a minimal architecture contract

Record or reference the following in existing project specifications. Do not create another document if those facts already exist.

| Item | Project value |
|---|---|
| Profile version and scope | Which Python production packages; explicit exclusions and transition scope |
| Package root(s) | Actual importable package names and source paths |
| Ownership map | Each package, coherent responsibility and public interface |
| Dependency rules | Permitted dependencies; prohibited imports, coupling and cycles |
| Composition boundary | Where concrete dependencies are wired |
| Methodology and toolchain | Adopted testing method, lock, formatting, lint, type checker, test and architecture commands |
| Legacy migration | Authorized existing violations, scope, correction plan, no new violations, applicable gate policy |

Existing legacy code that does not yet conform must not be falsely declared compliant. For incremental adoption, explicitly agree the affected scope and how debt is detected and retired. Do not suppress new architectural violations to make an existing codebase green. Preserve existing tests and contracts; use targeted behavioral regression evidence before, during, and after structural refactoring.

## 2. Example package organization

The following generic order-processing application is illustrative only; it is not a universal template.

```text
src/shop/
├── __init__.py
├── orders/
│   ├── __init__.py
│   ├── service.py
│   ├── models.py
│   └── ports.py
├── billing/
│   ├── __init__.py
│   ├── service.py
│   └── ports.py
├── adapters/
│   ├── __init__.py
│   ├── order_persistence.py
│   └── billing_provider.py
├── entrypoints/
│   ├── __init__.py
│   └── http.py
├── shared/
│   ├── __init__.py
│   └── identifiers.py
└── bootstrap.py
```

- `orders` and `billing` own their application behavior and intentional contracts.
- `adapters` implement technical integrations against those contracts; `entrypoints` translate transport requests, not business policy.
- `shared` owns genuinely common, independent types and primitives.
- `bootstrap` wires concrete instances. The project may instead colocate adapters with each domain when its approved dependency rules preserve the same separation.
- An explicit approved public facade or interface is needed for cross-package collaboration. A file called `ports.py` is only useful where an actual port exists.

Avoid the two extremes: a single flat collection of modules and a gratuitous hierarchy of empty packages/classes.

## 3. Bind structural rules to existing tools

The reference commands below assume an installed uv-managed project using the named development dependencies; adapt to the approved repository's actual commands, dependency groups and Python version. Do not replace established tools without authorization.

```bash
uv lock --check
uv sync --locked --all-groups
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy src
uv run --locked lint-imports
uv run --locked pytest -q
```

Use relevant integration/contract checks in addition to the tests above. The strict mypy setting belongs in the project's existing `pyproject.toml`. A project that already uses Basedpyright or another approved strict type checker can retain it.

### Illustrative Import Linter configuration

This example uses the fictional package layout above. Merge only the rules that match the *approved actual architecture* into the existing project configuration. Install and lock a compatible version of Import Linter through an approved dependency change. Do not assume this snippet is a full dependency allow-list.

```toml
[tool.importlinter]
root_package = "shop"

[[tool.importlinter.contracts]]
name = "Application policies do not depend on concrete edges"
type = "forbidden"
source_modules = ["shop.orders", "shop.billing"]
forbidden_modules = ["shop.adapters", "shop.entrypoints", "shop.bootstrap"]

[[tool.importlinter.contracts]]
name = "Shared primitives are independent of application features"
type = "forbidden"
source_modules = ["shop.shared"]
forbidden_modules = ["shop.orders", "shop.billing", "shop.adapters", "shop.entrypoints", "shop.bootstrap"]

[[tool.importlinter.contracts]]
name = "No import cycles among packages"
type = "acyclic_siblings"
ancestors = ["shop"]
```

Import Linter's forbidden contracts can check indirect as well as direct imports; acyclic-siblings contracts check cycles at package boundaries. Use protected/private-module or appropriate additional contracts for actual public API paths. For a complete permitted-dependency policy, derive additional rules from the project's map; verify newly added packages are covered. Acyclic imports alone do not establish architectural conformance. Dynamic imports, runtime dependency wiring, semantic ownership and OOP quality require other evidence or independent assessment.

References: [Forbidden contracts](https://import-linter.readthedocs.io/en/latest/contract_types/forbidden/), [Acyclic siblings](https://import-linter.readthedocs.io/en/latest/contract_types/acyclic_siblings/), [Contract types](https://import-linter.readthedocs.io/en/stable/contract_types/).

The example was checked against the documented configuration schema and parsed as TOML, but has not been executed against an installed Import Linter release or actual project source.

## 4. Verification coverage

| Concern | Evidence |
|---|---|
| Package ownership / new responsibility | Compare added files with approved map; coverage check or independent assessment |
| Forbidden imports and cycles | Real architecture tool results, negative fixture/check |
| Cohesive classes and meaningful methods | Independent diff evaluation; explain violations concretely |
| Dependency injection and encapsulation | Import contracts plus independent review of public interfaces/wiring |
| Types and style | Strict static type checker, Ruff or approved alternatives |
| Behavior | Specification-based tests, regression checks |
| Integration and security | Real dependencies where necessary; targeted risk-based evidence |
| Review readiness | Applicable results for accepted revision; human authorization |

A useful initial adoption test is a conformant application change followed by a deliberately prohibited import in an isolated branch. The latter must fail the required architecture gate even if behavioral tests pass. Revert the probe and confirm the gate passes again. Test the applicable CI/PR gate rather than trusting instructions alone.

## 5. Apply to an existing application

1. Inspect existing specifications, code, tests and tooling; identify responsibility boundaries and behavioral invariants.
2. Propose the smallest architecture-map and verification-policy change that addresses demonstrated structural deficiencies. Reuse valid existing engineering practices.
3. Obtain approval for the profile and transition scope before applying its mandatory constraints; configure project-native gates and demonstrate them.
4. Refactor in manageable, behavior-preserving increments. Keep public contracts stable unless separately authorized; rerun impacted tests, including integration tests for real constraints. Require independent assessment and human PR acceptance as already established by the project.

No custom checker, permanent review persona, mandatory domain-driven design model, or additional runtime infrastructure is required by this profile. Adopt only what is necessary to verify the actual project architecture.

## Complement import checks with package-layout conformance

An import graph cannot establish that packages represent the right responsibilities or that every new module belongs to a classified package. For projects susceptible to flat-package growth, use a small native test or existing architecture tool to compare actual source paths against the approved package map and permitted root-level exceptions. Check new top-level packages and root modules, including Python stub files; validate negative cases so a prohibited path demonstrably fails. Keep exceptions narrow and protected. Remove legacy path exceptions as migrations complete; never allow new structural debt by silently extending the exception list. During staged migrations, a temporary baseline is a no-regression guard, not evidence of final compliance. Independently assess semantic cohesion and dependency-rule coverage in addition to the automated checks.
