# Handoff Packet

REF_ID: U27-S08-KNOWLEDGE-READINESS-HANDOFF

## Objective

Ship Knowledge Readiness as an initial public Unit27 field kit positioned between Context Engine and Handoff Engine.

## Allowed Scope

- Public README and 60-second CLI path
- Suite integration documentation
- Claim boundaries
- Public validation summary
- Knowledge readiness manifest
- Eval cases
- Proof packet
- Boundary register
- Public-release verification script
- Wheel verification script

## Blocked Scope

- Claims of solved AI memory
- Claims of novelty or category invention
- Claims of market validation
- Claims of enterprise readiness
- Renumbering existing Unit27 public kit structural classes
- Publishing source-specific validation notes, local paths, or non-public workflow names

## Acceptance Checks

- README uses `U27-S08` and `OPERATING_POSITION: 03/08`.
- README states `SOURCE_STATUS: PUBLIC_PACKAGE`.
- Suite integration doc preserves existing public kit structural IDs.
- Boundary register blocks solved-memory, novelty, market-validation, and enterprise-readiness claims.
- Validation log includes multiple handoff-changing tests without exposing source-specific run details.
- JSON files parse.
- `scripts/verify_public_release.py` passes.
- `scripts/verify_wheel.py` passes against a freshly built wheel.

## Next Step

Add the repo to the Unit27 field-kit suite index using `docs/suite-index-patch.md`.
