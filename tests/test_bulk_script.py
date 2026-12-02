import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BulkScriptTests(unittest.TestCase):
    def test_command_line_generation_and_overwrite_guard(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "sample.json"
            command = [
                sys.executable, "-m", "scripts.generate_bulk",
                "--count", "12", "--output", str(target),
            ]
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            rows = json.loads(target.read_text())
            self.assertEqual(len(rows), 12)
            original = target.read_bytes()
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(target.read_bytes(), original)
            result = subprocess.run(
                [*command, "--overwrite"], cwd=ROOT, capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 0, result.stderr)
