import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from knowledge_readiness.cli import main


class KnowledgeReadinessCliTests(unittest.TestCase):
    def run_cli(self, args):
        stdout = StringIO()
        stderr = StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(args)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_init_creates_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, stdout, stderr = self.run_cli(["init", "--root", tmp])

            self.assertEqual(code, 0, stderr)
            self.assertIn("Initialized knowledge readiness workspace", stdout)
            self.assertTrue((Path(tmp) / "u27").exists())
            self.assertTrue((Path(tmp) / "evals").exists())

    def test_audit_requires_input_file(self):
        code, stdout, stderr = self.run_cli(["audit"])

        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("input file is required", stderr)

    def test_audit_writes_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_path = Path(tmp) / "knowledge_items.json"
            input_path.write_text(
                json.dumps(
                    {
                        "items": [
                            {
                                "id": "C-01",
                                "claim": "Refunds over $500 require founder approval.",
                                "source": "Old onboarding doc",
                                "target_use": ["onboarding"],
                                "conflicts_with": ["C-02"],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            code, stdout, stderr = self.run_cli(["audit", str(input_path), "--root", tmp])

            self.assertEqual(code, 0, stderr)
            self.assertIn("Knowledge readiness manifest written", stdout)
            manifest = json.loads((Path(tmp) / "u27" / "knowledge_readiness_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["items"][0]["readiness_status"], "disputed")

    def test_inspect_reports_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.run_cli(["demo", "--root", tmp])

            code, stdout, stderr = self.run_cli(["inspect", str(Path(tmp) / "u27" / "knowledge_readiness_manifest.json")])

            self.assertEqual(code, 0, stderr)
            self.assertIn("Items:", stdout)
            self.assertIn("disputed", stdout)

    def test_demo_writes_packet(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, stdout, stderr = self.run_cli(["demo", "--root", tmp])

            self.assertEqual(code, 0, stderr)
            self.assertIn("Demo knowledge readiness packet written", stdout)
            self.assertTrue((Path(tmp) / "u27" / "KNOWLEDGE_READINESS_PACKET.md").exists())


if __name__ == "__main__":
    unittest.main()
