# Release Readiness

Status: initial public release ready

## Ready Now

- Public repo-shaped package exists.
- README has Unit27-style metadata, narrow question, public status, 60-second CLI path, and explicit input contract.
- Suite position is defined without renumbering existing public kits.
- Public validation summary records handoff-changing runs without exposing source-specific run details.
- Claim boundaries explicitly block novelty, solved-memory, enterprise-readiness, and market-validation claims.
- JSON schema exists.
- Release artifacts exist under `u27/`.
- Small deterministic CLI exists with `init`, `audit`, `inspect`, and `demo` commands.
- Unit tests cover core classification and CLI artifact generation.
- Local wheel build has been verified with the bundled Python runtime.
- Public-release verification script exists.
- Package metadata requires Python 3.10+.

## Public Release Conditions

Public release is acceptable only if:

1. `python3 scripts/verify_public_release.py` passes.
2. README keeps `SOURCE_STATUS: PUBLIC_RELEASE`.
3. `docs/suite-integration.md` preserves `U27-S08` and `OPERATING_POSITION: 03/08`.
4. `u27/BOUNDARY_REGISTER.md` blocks solved-memory, novelty, market-validation, and enterprise-readiness claims.
5. Validation examples show actual handoff changes.
6. `PYTHONPATH=src python3 -m unittest discover -s tests` passes.
7. `scripts/verify_wheel.py` passes against a freshly built wheel.

## Authentic Incorporation Test

Knowledge Readiness is authentically incorporated into the Unit27 suite only if all three are true:

1. It sits between Context and Handoff.
2. It changes downstream handoffs, not just labels context.
3. It leaves Proof, Boundary, Eval, and u27-check responsible for their existing jobs.

If any of those fail in future use, fold the useful statuses into Context Engine instead of preserving a standalone kit.
