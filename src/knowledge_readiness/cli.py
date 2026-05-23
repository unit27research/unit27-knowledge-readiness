"""Command-line interface for Unit27 Knowledge Readiness."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from knowledge_readiness.core import KnowledgeReadinessError, audit_items, create_demo, load_input, write_audit


def command_init(args: argparse.Namespace) -> int:
    root = Path(args.root)
    (root / "u27").mkdir(parents=True, exist_ok=True)
    (root / "evals").mkdir(parents=True, exist_ok=True)
    print(f"Initialized knowledge readiness workspace: {root}")
    return 0


def command_audit(args: argparse.Namespace) -> int:
    if not args.input:
        print("knowledge-readiness: input file is required for audit", file=sys.stderr)
        return 2
    try:
        manifest = audit_items(load_input(args.input))
    except KnowledgeReadinessError as exc:
        print(f"knowledge-readiness: {exc}", file=sys.stderr)
        return 2

    paths = write_audit(args.root, manifest)
    print(f"Knowledge readiness manifest written: {paths['manifest']}")
    print(f"Knowledge readiness packet written: {paths['packet']}")
    print(f"Proof cases written: {paths['proof_cases']}")
    return 0


def command_inspect(args: argparse.Namespace) -> int:
    path = Path(args.path)
    if not path.exists():
        print(f"knowledge-readiness: manifest not found: {path}", file=sys.stderr)
        return 2
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"knowledge-readiness: invalid manifest JSON: {path}: {exc}", file=sys.stderr)
        return 2

    counts = manifest.get("summary", {}).get("status_counts", {})
    print(f"Scenario: {manifest.get('scenario', 'unknown')}")
    print(f"Items: {manifest.get('summary', {}).get('items', len(manifest.get('items', [])))}")
    print(f"Blocked Items: {manifest.get('summary', {}).get('blocked_items', 'unknown')}")
    for status, count in counts.items():
        print(f"- {status}: {count}")
    return 0


def command_demo(args: argparse.Namespace) -> int:
    paths = create_demo(args.root)
    print(f"Demo knowledge readiness packet written: {paths['packet']}")
    print(f"Demo manifest written: {paths['manifest']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="knowledge-readiness",
        description="Classify internal knowledge before it becomes handoff, automation, onboarding, memory, or public proof.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="Create knowledge readiness artifact directories.")
    init_parser.add_argument("--root", default=".", help="Project root for generated artifacts.")
    init_parser.set_defaults(func=command_init)

    audit_parser = subparsers.add_parser("audit", help="Audit structured knowledge items.")
    audit_parser.add_argument("input", nargs="?", help="JSON file containing an `items` list.")
    audit_parser.add_argument("--root", default=".", help="Project root for generated artifacts.")
    audit_parser.set_defaults(func=command_audit)

    inspect_parser = subparsers.add_parser("inspect", help="Inspect a knowledge readiness manifest.")
    inspect_parser.add_argument("path", nargs="?", default="u27/knowledge_readiness_manifest.json", help="Manifest path.")
    inspect_parser.set_defaults(func=command_inspect)

    demo_parser = subparsers.add_parser("demo", help="Create a demo project and audit packet.")
    demo_parser.add_argument("--root", default="knowledge-readiness-demo", help="Demo project root.")
    demo_parser.set_defaults(func=command_demo)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
