# Security review task brief

Use with [independent evaluation](../REVIEW.md). Scope analysis to changes and impacted assets, trust boundaries and abuse cases; investigate material risks even if the functional tests pass.

- Evaluate authentication, authorization, ownership and isolation, untrusted input and output handling, credential and sensitive-data exposure, data lifecycle, external calls and least privilege as applicable.
- Inspect failure/recovery paths and bypasses (including indirect access and conflicting identity/tenant context), dependency changes, configuration, logging and safe defaults. Verify relevant negative and integration tests rather than assuming static checks prove security.
- Run safe project-authorized scans and tests where appropriate. Do not probe real user data, external targets, or protected systems without authorization. Identify unavailable coverage, limitations and residual risk explicitly.
- Report material findings with concrete evidence, applicable security obligation, impact, blocking status and corrected outcome. Do not waive mandatory violations or accept risk on the owner's behalf. Use the shared disposition format.
