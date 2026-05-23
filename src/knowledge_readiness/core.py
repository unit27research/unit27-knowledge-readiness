"""Core deterministic audit rules for Unit27 Knowledge Readiness."""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


SCHEMA_VERSION = "0.1"
SYSTEM_CLASS = "U27-S08"

STATUS_ORDER = (
    "observed",
    "source-anchored",
    "verified",
    "role-ready",
    "action-ready",
    "restricted",
    "disputed",
    "expired",
)


class KnowledgeReadinessError(Exception):
    """Raised when a knowledge readiness audit cannot be completed."""


def normalize_items(items: Iterable[str] | None) -> list[str]:
    if not items:
        return []
    normalized: list[str] = []
    for item in items:
        value = str(item).strip()
        if value and value not in normalized:
            normalized.append(value)
    return normalized


def audit_items(payload: dict[str, Any], generated_at: str | None = None) -> dict[str, Any]:
    raw_items = payload.get("items")
    if not isinstance(raw_items, list) or not raw_items:
        raise KnowledgeReadinessError("Input JSON must include a non-empty `items` list.")

    timestamp = generated_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    audited = [_audit_item(item) for item in raw_items]
    counts = Counter(item["readiness_status"] for item in audited)

    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": timestamp,
        "system_class": SYSTEM_CLASS,
        "packet_id": payload.get("packet_id", "knowledge-readiness-audit"),
        "scenario": payload.get("scenario", "Knowledge readiness audit"),
        "suite_position": "Stack Engine -> Context Engine -> Knowledge Readiness -> Handoff Engine -> Eval Bench -> Proof Ledger -> Boundary Engine -> u27-check",
        "summary": {
            "items": len(audited),
            "status_counts": {status: counts.get(status, 0) for status in STATUS_ORDER if counts.get(status, 0)},
            "blocked_items": sum(1 for item in audited if item["blocked_use"]),
        },
        "items": audited,
    }


def _audit_item(item: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(item, dict):
        raise KnowledgeReadinessError("Each item must be an object.")

    item_id = str(item.get("id") or "item").strip()
    claim = str(item.get("claim") or "").strip()
    if not claim:
        raise KnowledgeReadinessError(f"Item {item_id} is missing a claim.")

    target_use = normalize_items(item.get("target_use"))
    source = str(item.get("source") or "").strip()
    conflicts = normalize_items(item.get("conflicts_with"))
    owner = str(item.get("owner") or item.get("owner_or_reviewer") or "").strip()
    sensitive = bool(item.get("sensitive") or item.get("restricted"))
    stale = bool(item.get("stale") or item.get("expired"))
    verified = bool(item.get("verified"))
    actionable = bool(item.get("actionable"))
    public_claim = bool(item.get("public_claim"))

    status = _classify_status(
        source=source,
        conflicts=conflicts,
        sensitive=sensitive,
        stale=stale,
        verified=verified,
        owner=owner,
        actionable=actionable,
        target_use=target_use,
        public_claim=public_claim,
    )
    allowed, blocked = _uses_for_status(status, target_use)
    handoff = _handoff_impact(status, claim, owner, target_use, conflicts)

    return {
        "id": item_id,
        "claim": claim,
        "source": source or None,
        "readiness_status": status,
        "allowed_use": allowed,
        "blocked_use": blocked,
        "owner_or_reviewer": owner or _default_owner(status),
        "review_trigger": _review_trigger(status, target_use),
        "handoff_impact": handoff,
        "notes": str(item.get("notes") or "").strip(),
    }


def _classify_status(
    *,
    source: str,
    conflicts: list[str],
    sensitive: bool,
    stale: bool,
    verified: bool,
    owner: str,
    actionable: bool,
    target_use: list[str],
    public_claim: bool,
) -> str:
    if stale:
        return "expired"
    if conflicts:
        return "disputed"
    if sensitive or public_claim:
        return "restricted"
    if verified and owner and actionable:
        return "action-ready"
    if owner and source:
        return "role-ready"
    if verified:
        return "verified"
    if source:
        return "source-anchored"
    return "observed"


def _uses_for_status(status: str, target_use: list[str]) -> tuple[list[str], list[str]]:
    targets = target_use or ["handoff"]
    if status == "observed":
        return ["discussion"], targets
    if status == "source-anchored":
        return ["cautious summary", "owner review"], _action_targets(targets)
    if status == "verified":
        return ["internal planning", "reusable context"], []
    if status == "role-ready":
        return targets, _automation_targets(targets)
    if status == "action-ready":
        return targets, []
    if status == "restricted":
        return ["internal review"], ["public claim", "automation", "broad onboarding"]
    if status == "disputed":
        return ["review", "contradiction review"], targets
    if status == "expired":
        return ["archive"], targets
    return ["review"], targets


def _action_targets(targets: list[str]) -> list[str]:
    blocked = []
    for target in targets:
        if target in {"automation", "action", "task", "handoff", "onboarding"}:
            blocked.append(target)
    return blocked


def _automation_targets(targets: list[str]) -> list[str]:
    return [target for target in targets if target in {"automation", "public claim"}]


def _handoff_impact(status: str, claim: str, owner: str, targets: list[str], conflicts: list[str]) -> str:
    if status == "disputed":
        conflict_note = f" with {', '.join(conflicts)}" if conflicts else ""
        return f"Resolve conflict{conflict_note} before using this knowledge for {', '.join(targets) or 'handoff'}."
    if status == "expired":
        return "Do not reuse as current; find a current owner or source before handoff."
    if status == "restricted":
        return "Keep local or owner-reviewed; do not use for public claims, broad onboarding, or automation."
    if status == "observed":
        return "Do not hand off as fact; anchor to a source before reuse."
    if status == "source-anchored":
        return "Use only with caveats; verify with an owner before action or automation."
    if status == "verified":
        return "Safe for internal planning; add owner review before action if risk is high."
    if status == "role-ready":
        reviewer = owner or "the relevant owner"
        return f"Safe to include in role-specific guidance with {reviewer} as reviewer."
    if status == "action-ready":
        return "Safe to include in the next handoff after normal approval gates."
    return f"Review before handoff: {claim}"


def _default_owner(status: str) -> str:
    if status in {"disputed", "expired", "restricted", "source-anchored"}:
        return "owner review required"
    return "not specified"


def _review_trigger(status: str, targets: list[str]) -> str:
    target_text = ", ".join(targets) if targets else "handoff"
    if status in {"disputed", "expired"}:
        return f"Before using for {target_text}"
    if status == "restricted":
        return "Before any broader reuse or public-facing use"
    if status == "source-anchored":
        return f"Before action, automation, or onboarding handoff"
    if status == "role-ready":
        return "When the role, audience, or owner changes"
    if status == "action-ready":
        return "After completion or when source changes"
    return "Before promotion"


def render_packet(manifest: dict[str, Any]) -> str:
    lines = [
        "# Knowledge Readiness Packet",
        "",
        "`SOURCE_STATUS: GENERATED_REVIEW_PACKET`",
        "`ACCESS_STATUS: REVIEW_REQUIRED`",
        "",
        f"Generated: {manifest['generated_at']}",
        f"System Class: {manifest['system_class']}",
        "",
        "## Scenario",
        "",
        manifest["scenario"],
        "",
        "## Summary",
        "",
        f"- Items: {manifest['summary']['items']}",
        f"- Blocked items: {manifest['summary']['blocked_items']}",
        "",
        "## Items",
    ]
    for item in manifest["items"]:
        lines.extend(
            [
                "",
                f"### {item['id']}: {item['readiness_status']}",
                "",
                f"- Claim: {item['claim']}",
                f"- Source: {item['source'] or 'none'}",
                f"- Allowed use: {', '.join(item['allowed_use']) or 'none'}",
                f"- Blocked use: {', '.join(item['blocked_use']) or 'none'}",
                f"- Owner / reviewer: {item['owner_or_reviewer']}",
                f"- Review trigger: {item['review_trigger']}",
                f"- Handoff impact: {item['handoff_impact']}",
            ]
        )
    return "\n".join(lines) + "\n"


def proof_cases(manifest: dict[str, Any]) -> dict[str, Any]:
    return {
        "suite": "knowledge-readiness",
        "cases": [
            {
                "id": "knowledge-readiness-manifest-written",
                "claim": "Knowledge Readiness wrote a manifest from structured input.",
                "expected": "u27/knowledge_readiness_manifest.json exists and parses as JSON.",
                "limits": ["This does not certify truth; it records deterministic readiness classification."],
            },
            {
                "id": "knowledge-readiness-packet-written",
                "claim": "Knowledge Readiness wrote a reviewer-facing packet.",
                "expected": "u27/KNOWLEDGE_READINESS_PACKET.md exists and summarizes status and handoff impact.",
                "limits": ["This packet informs handoff; it does not execute work."],
            },
            {
                "id": "unready-context-blocked",
                "claim": "Unready context was blocked or routed for review before handoff.",
                "expected": f"{manifest['summary']['blocked_items']} item(s) recorded blocked uses.",
                "limits": ["Blocked use is based on declared structured item fields."],
            },
        ],
    }


def write_audit(root: str | Path, manifest: dict[str, Any]) -> dict[str, Path]:
    project_root = Path(root).absolute()
    u27_dir = project_root / "u27"
    evals_dir = project_root / "evals"
    u27_dir.mkdir(parents=True, exist_ok=True)
    evals_dir.mkdir(parents=True, exist_ok=True)

    manifest_path = u27_dir / "knowledge_readiness_manifest.json"
    packet_path = u27_dir / "KNOWLEDGE_READINESS_PACKET.md"
    proof_cases_path = evals_dir / "proof_cases.json"

    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    packet_path.write_text(render_packet(manifest), encoding="utf-8")
    proof_cases_path.write_text(json.dumps(proof_cases(manifest), indent=2) + "\n", encoding="utf-8")
    return {"manifest": manifest_path, "packet": packet_path, "proof_cases": proof_cases_path}


def load_input(path: str | Path) -> dict[str, Any]:
    input_path = Path(path)
    try:
        return json.loads(input_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise KnowledgeReadinessError(f"Invalid JSON input: {input_path}") from exc


def create_demo(root: str | Path) -> dict[str, Path]:
    project_root = Path(root).absolute()
    examples_dir = project_root / "examples" / "sample-project"
    examples_dir.mkdir(parents=True, exist_ok=True)
    input_path = examples_dir / "knowledge_items.json"
    input_payload = demo_payload()
    input_path.write_text(json.dumps(input_payload, indent=2) + "\n", encoding="utf-8")
    manifest = audit_items(input_payload, generated_at="2026-01-01T00:00:00+00:00")
    return write_audit(project_root, manifest)


def demo_payload() -> dict[str, Any]:
    return {
        "packet_id": "knowledge-readiness-demo",
        "scenario": "Customer success onboarding and AI-assisted support handoff",
        "items": [
            {
                "id": "C-01",
                "claim": "Refunds over $500 require founder approval.",
                "source": "Old onboarding doc",
                "target_use": ["onboarding", "automation"],
                "conflicts_with": ["C-02"],
            },
            {
                "id": "C-03",
                "claim": "Enterprise accounts should never receive automated refund replies.",
                "source": "Founder meeting note",
                "target_use": ["onboarding", "automation"],
                "owner": "Founder",
            },
            {
                "id": "C-08",
                "claim": "New CSM should shadow three escalation calls before replying solo.",
                "source": "Support lead instruction",
                "target_use": ["onboarding", "task"],
                "owner": "Support lead",
                "verified": True,
                "actionable": True,
            },
        ],
    }
