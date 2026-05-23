#!/usr/bin/env python3
"""Verify the Knowledge Readiness public-release package."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


REQUIRED_FILES = [
    "README.md",
    "LICENSE",
    "RELEASE_NOTES.md",
    "FIELD_KIT.md",
    "pyproject.toml",
    "docs/claim-boundaries.md",
    "docs/market-overlap.md",
    "docs/suite-integration.md",
    "docs/release-readiness.md",
    "docs/suite-index-patch.md",
    "docs/validation-log.md",
    "schemas/knowledge_readiness_manifest.schema.json",
    "u27/knowledge_readiness_manifest.json",
    "u27/KNOWLEDGE_READINESS_PACKET.md",
    "u27/HANDOFF_PACKET.md",
    "u27/PROOF_PACKET.md",
    "u27/BOUNDARY_REGISTER.md",
    "evals/eval_cases.json",
    "examples/sample-project/knowledge_items.json",
    "examples/sample-project/handoff-before-after.md",
    "src/knowledge_readiness/__init__.py",
    "src/knowledge_readiness/core.py",
    "src/knowledge_readiness/cli.py",
    "tests/test_core.py",
    "tests/test_cli.py",
    "scripts/verify_wheel.py",
    "scripts/verify_public_release.py",
]

FORBIDDEN_PUBLIC_STRINGS = [
    "Jor" + "dan",
    "Car" + "ver",
    "Gra" + "nola",
    "Josh" + "ua",
    "Blood" + "worth",
    "/" + "Users/",
    "Documents/" + "Codex",
    "".join(("PRI", "VATE_DRAFT")),
    "".join(("PRI", "VATE_REVIEW_ONLY")),
    "not approved for " + "public",
]

PUBLIC_TEXT_FILES = [
    "README.md",
    "RELEASE_NOTES.md",
    "FIELD_KIT.md",
    "docs/claim-boundaries.md",
    "docs/market-overlap.md",
    "docs/suite-integration.md",
    "docs/release-readiness.md",
    "docs/suite-index-patch.md",
    "docs/validation-log.md",
    "u27/KNOWLEDGE_READINESS_PACKET.md",
    "u27/HANDOFF_PACKET.md",
    "u27/PROOF_PACKET.md",
    "u27/BOUNDARY_REGISTER.md",
]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def require(condition: bool, message: str, failures: list[str]) -> None:
    if not condition:
        failures.append(message)


def main() -> int:
    failures: list[str] = []

    for file_path in REQUIRED_FILES:
        require((ROOT / file_path).is_file(), f"missing required file: {file_path}", failures)

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1

    readme = read("README.md")
    pyproject = read("pyproject.toml")
    suite = read("docs/suite-integration.md")
    suite_patch = read("docs/suite-index-patch.md")
    boundaries = read("u27/BOUNDARY_REGISTER.md")
    validation = read("docs/validation-log.md")

    require("SOURCE_STATUS: PUBLIC_PACKAGE" in readme, "README missing public source status", failures)
    require("ACCESS_STATUS: CLEARED_FOR_EXTERNAL_USE" in readme, "README missing public access status", failures)
    require("U27-S08" in readme, "README missing U27-S08 structural class", failures)
    require("OPERATING_POSITION: 03/08" in readme, "README missing operating position 03/08", failures)
    require("requires-python = \">=3.10\"" in pyproject, "pyproject must require Python 3.10+", failures)
    require("knowledge-readiness = \"knowledge_readiness.cli:main\"" in pyproject, "pyproject missing CLI entry point", failures)
    require("package-dir = { \"\" = \"src\" }" in pyproject, "pyproject missing src package-dir mapping", failures)
    require("demo --root" in readme, "README missing CLI demo command", failures)
    require("audit examples/sample-project/knowledge_items.json" in readme, "README missing sample audit command", failures)
    require("examples/sample-project/handoff-before-after.md" in readme, "README missing sample handoff delta link", failures)
    require("## Input Contract" in readme, "README missing input contract section", failures)
    require('"claim": "Refunds over $500 require founder approval."' in readme, "README missing concrete input example", failures)
    require(
        "Context Engine -> Knowledge Readiness -> Handoff Engine" in readme,
        "README missing Context -> Knowledge -> Handoff sequence",
        failures,
    )
    require("unit27-knowledge-readiness" in suite, "suite integration missing repo name", failures)
    require("unit27-knowledge-readiness" in suite_patch, "suite index patch missing repo name", failures)
    require("U27-S08-KNOWLEDGE-READINESS" in suite, "suite integration missing ref id", failures)
    require("solves AI memory" in boundaries, "boundary register missing solved-memory blocked claim", failures)
    require("novel category with no adjacent work" in boundaries, "boundary register missing novelty blocked claim", failures)
    require(validation.count("| Pass |") >= 5, "validation log must include at least five pass rows", failures)
    require("Handoff Changed? |" in validation, "validation log missing handoff-changed column", failures)

    for text_file in PUBLIC_TEXT_FILES:
        contents = read(text_file)
        for forbidden in FORBIDDEN_PUBLIC_STRINGS:
            require(forbidden not in contents, f"public file {text_file} contains forbidden string: {forbidden}", failures)

    for json_file in [
        "schemas/knowledge_readiness_manifest.schema.json",
        "u27/knowledge_readiness_manifest.json",
        "evals/eval_cases.json",
    ]:
        try:
            json.loads(read(json_file))
        except json.JSONDecodeError as exc:
            failures.append(f"invalid JSON in {json_file}: {exc}")

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1

    print("Knowledge Readiness public-release verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
