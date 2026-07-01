import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class CreatorQuestionForgeTests(unittest.TestCase):
    def test_guest_dossier_generates_question_arc(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "question-arc.md"
            json_out = Path(temp) / "question-arc.json"
            completed = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "creator_question_forge",
                    "--source",
                    str(ROOT / "fixtures" / "guest-dossier.json"),
                    "--brief",
                    str(ROOT / "fixtures" / "operating-brief.json"),
                    "--dashboard",
                    str(ROOT / "fixtures" / "service-dashboard.json"),
                    "--out",
                    str(out),
                    "--json-out",
                    str(json_out),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            text = out.read_text(encoding="utf-8")
            self.assertIn("Creator Question Forge", text)
            self.assertIn("Question Arcs", text)
            data = json.loads(json_out.read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(data["question_arcs"]), 3)
            self.assertTrue(data["evidence_table"])
            self.assertTrue(data["risk_review"])

    def test_minimal_dossier_still_generates_core_arcs(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "minimal.md"
            completed = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "creator_question_forge",
                    "--source",
                    str(ROOT / "fixtures" / "minimal-dossier.json"),
                    "--brief",
                    str(ROOT / "fixtures" / "operating-brief.json"),
                    "--dashboard",
                    str(ROOT / "fixtures" / "service-dashboard.json"),
                    "--out",
                    str(out),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("origin and context", out.read_text(encoding="utf-8"))

    def test_missing_dashboard_errors(self):
        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "creator_question_forge",
                "--source",
                str(ROOT / "fixtures" / "guest-dossier.json"),
                "--brief",
                str(ROOT / "fixtures" / "operating-brief.json"),
                "--dashboard",
                "missing.json",
                "--out",
                "unused.md",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(completed.returncode, 0)


if __name__ == "__main__":
    unittest.main()

