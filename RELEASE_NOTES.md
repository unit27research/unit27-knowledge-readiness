# Release Notes

## U27-S08 Knowledge Readiness

### v0.1.2

Status: public footprint cleanup

Date: 2026-05-23

## Summary

This patch aligns the repository with the updated Unit27 public footprint:

- Adds GitHub Actions CI for tests, CLI checks, JSON validation, public-release verification, wheel build, and wheel inspection.
- Normalizes release status language with the rest of the Unit27 public field-kit suite.
- Cleans the suite-integration patch note now that Knowledge Readiness is incorporated.
- Aligns package metadata and runtime version at `0.1.2`.

### v0.1.1

Status: public wording cleanup

Date: 2026-05-23

## Summary

This patch tightens public wording after release review:

- Replaces behind-the-scenes validation language with package-validation language.
- Removes ambiguous behind-the-scenes framing from public docs where it does not describe the subject matter.
- Keeps claim boundaries against solved-memory, novelty, market-validation, and enterprise-readiness claims.

### v0.1.0

Status: initial public release

Date: 2026-05-23

## Summary

Knowledge Readiness is a CLI-backed Unit27 field kit for classifying internal knowledge before it becomes onboarding material, AI memory, workflow automation context, agent handoff material, or public proof.

It sits between Context Engine and Handoff Engine:

```text
Stack Engine -> Context Engine -> Knowledge Readiness -> Handoff Engine -> Eval Bench -> Proof Ledger -> Boundary Engine -> u27-check
```

## What Changed For Public Release

- Added Unit27-style README with structural class, operating position, public release status, narrow question, system position, verification, and guardrails.
- Assigned `U27-S08` as structural class and `OPERATING_POSITION: 03/08` to avoid renumbering existing public kits.
- Added a deterministic Python CLI with `init`, `audit`, `inspect`, and `demo` commands.
- Added core and CLI unit tests.
- Added public sample input under `examples/sample-project/`.
- Added public validation summary without internal run details.
- Added suite integration documentation and exact field-kit table.
- Added public-release verifier and wheel verifier.
- Added `u27/` release artifacts:
  - `knowledge_readiness_manifest.json`
  - `KNOWLEDGE_READINESS_PACKET.md`
  - `HANDOFF_PACKET.md`
  - `PROOF_PACKET.md`
  - `BOUNDARY_REGISTER.md`
- Added eval cases.
- Added MIT license.

## Current Claim

Safe public claim:

> Knowledge Readiness classifies internal knowledge before it becomes AI memory, onboarding material, workflow automation context, agent handoff material, or public proof.

## Blocked Claims

- This solves AI memory.
- This is a novel category with no adjacent work.
- Unit27 invented governed memory.
- This is enterprise-ready.
- This is market-validated.
- This replaces Context Engine, Handoff Engine, or Boundary Engine.

## Release Decision

Prepared for inclusion in the Unit27 field-kit suite as an initial public field kit.
