"""Smoke tests: the Fold's standalone verifier scripts must run to completion.

Each test invokes one script as a subprocess and asserts a zero exit status.
This puts the verifiers under the CI test discovery (python -m unittest
discover -s tests), so a regression in a verifier fails the build.
"""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(script: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / "tools" / script)],
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=300,
    )


class ToolScriptsRun(unittest.TestCase):
    def _check(self, script: str) -> None:
        result = run(script)
        self.assertEqual(
            result.returncode,
            0,
            f"{script} exited {result.returncode}\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )

    def test_date_numbers(self):
        self._check("date_numbers.py")

    def test_minimal_operations(self):
        self._check("minimal_operations.py")

    def test_fold_char2_law_check(self):
        self._check("fold_char2_law_check.py")

    def test_fold_char2_homogeneous_space(self):
        self._check("fold_char2_homogeneous_space.py")

    def test_fold_char2_identity_kernel(self):
        self._check("fold_char2_identity_kernel.py")

    def test_fold_char2_cocycle_hopf(self):
        self._check("fold_char2_cocycle_hopf.py")

    def test_fold_d4_modular_center(self):
        self._check("fold_d4_modular_center.py")

    def test_fold_char2_conjugation_audit(self):
        self._check("fold_char2_conjugation_audit.py")

    def test_classical_choice_audit(self):
        self._check("classical_choice_audit.py")

    def test_lean_markdown_audit(self):
        self._check("lean_markdown_audit.py")


if __name__ == "__main__":
    unittest.main()
