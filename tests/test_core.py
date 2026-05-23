import json
import tempfile
import unittest
from pathlib import Path

from knowledge_readiness.core import audit_items, create_demo, write_audit


class KnowledgeReadinessCoreTests(unittest.TestCase):
    def test_audit_marks_conflicting_claim_as_disputed_and_blocks_handoff(self):
        payload = {
            "items": [
                {
                    "id": "C-01",
                    "claim": "Refunds over $500 require founder approval.",
                    "source": "Old onboarding doc",
                    "target_use": ["onboarding", "automation"],
                    "conflicts_with": ["C-02"],
                }
            ]
        }

        result = audit_items(payload, generated_at="2026-01-01T00:00:00+00:00")
        item = result["items"][0]

        self.assertEqual(item["readiness_status"], "disputed")
        self.assertIn("onboarding", item["blocked_use"])
        self.assertIn("automation", item["blocked_use"])
        self.assertIn("review", item["allowed_use"])
        self.assertIn("Resolve conflict", item["handoff_impact"])

    def test_audit_marks_verified_owner_backed_item_as_action_ready(self):
        payload = {
            "items": [
                {
                    "id": "C-08",
                    "claim": "New hire should shadow three escalation calls.",
                    "source": "Support lead instruction",
                    "target_use": ["onboarding", "task"],
                    "verified": True,
                    "owner": "Support lead",
                    "actionable": True,
                }
            ]
        }

        result = audit_items(payload, generated_at="2026-01-01T00:00:00+00:00")
        item = result["items"][0]

        self.assertEqual(item["readiness_status"], "action-ready")
        self.assertIn("onboarding", item["allowed_use"])
        self.assertEqual(item["blocked_use"], [])
        self.assertIn("Safe to include", item["handoff_impact"])

    def test_write_audit_writes_manifest_packet_and_proof_cases(self):
        payload = {
            "items": [
                {
                    "id": "C-03",
                    "claim": "Enterprise refund replies require human review.",
                    "source": "Founder meeting note",
                    "target_use": ["onboarding"],
                    "owner": "Founder",
                }
            ]
        }

        with tempfile.TemporaryDirectory() as tmp:
            result = audit_items(payload, generated_at="2026-01-01T00:00:00+00:00")
            paths = write_audit(tmp, result)

            self.assertTrue(paths["manifest"].exists())
            self.assertTrue(paths["packet"].exists())
            self.assertTrue(paths["proof_cases"].exists())
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
            packet = paths["packet"].read_text(encoding="utf-8")

        self.assertEqual(manifest["schema_version"], "0.1")
        self.assertIn("# Knowledge Readiness Packet", packet)
        self.assertIn("Enterprise refund replies", packet)

    def test_create_demo_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = create_demo(tmp)
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))

        self.assertEqual(manifest["generated_at"], "2026-01-01T00:00:00+00:00")
        self.assertEqual(manifest["items"][0]["readiness_status"], "disputed")


if __name__ == "__main__":
    unittest.main()
