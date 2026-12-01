# SPDX-License-Identifier: MIT
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/fencun-writing/scripts/check_scope.py"


class ScopeTests(unittest.TestCase):
    def check(self, before, after, start, end):
        with tempfile.TemporaryDirectory() as tmp:
            original, edited = [Path(tmp) / name for name in ("before.md", "after.md")]
            original.write_bytes(before)
            edited.write_bytes(after)
            result = subprocess.run([sys.executable, SCRIPT, original, edited, "--lines", str(start), str(end)],
                                    capture_output=True, text=True)
            return result.returncode

    def test_replace_or_remove_authorized_lines(self):
        for new in (b"head\r\nlonger\nblock\ntail", b"head\r\ntail"):
            self.assertEqual(self.check(b"head\r\nold\ntail", new, 2, 2), 0)

    def test_protected_lines_and_endings(self):
        for new in (b"head\nnew\ntail", b"head\r\nnew\ntail\n", b"head\r\nnewtail"):
            self.assertEqual(self.check(b"head\r\nold\ntail", new, 2, 2), 1)

    def test_repeated_protected_lines_cannot_overlap(self):
        self.assertEqual(self.check(b"same\nold\nsame\n", b"same\n", 2, 2), 1)

    def test_file_edges_and_invalid_input(self):
        self.assertEqual(self.check(b"first\nlast", b"last", 1, 1), 0)
        self.assertEqual(self.check(b"first\nlast", b"first\n", 2, 2), 0)
        self.assertEqual(self.check(b"one", b"", 1, 1), 0)
        self.assertEqual(self.check(b"one", b"two", 1, 2), 2)
        self.assertEqual(self.check(b"", b"new", 1, 1), 2)
