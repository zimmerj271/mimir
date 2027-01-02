# Architecture review task brief

Use with [independent evaluation](../REVIEW.md). Evaluate conformance to approved system intent and architecture rather than prescribing your preferred internal design.

- Trace changed behavior to its owning responsibility, package and public contract. Inspect package membership, entry points, composition, dependency direction, forbidden/transitive imports, cycles and unauthorized responsibility changes.
- Verify that executable architecture checks cover affected boundaries and package inventory; inspect missing rules and any exceptions. A passing import check alone does not prove cohesive organization or coverage.
- For an adopted Python OOP profile, inspect whether business behavior lives in appropriate classes and packages, dependency injection is explicit, interfaces are meaningful, and shared utilities do not become a dumping ground. Assess meaningful responsibility cohesion, not merely directory counts.
- Evaluate affected quality attributes, contracts, lifecycle and trust boundaries; verify that consequential design changes were authorized. For legacy debt, distinguish staged, explicitly authorized remediation from new nonconformance.
- Report findings with concrete evidence, applicable boundary or requirement, impact, blocking status and corrected outcome. Use the shared disposition format.
