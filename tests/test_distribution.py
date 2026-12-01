# SPDX-License-Identifier: MIT
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from tools.package_skill import ROOT, build


class DistributionTests(unittest.TestCase):
    def test_advertised_version_matches_installable_skill(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(marketplace["plugins"][0]["name"], plugin["name"])
        skill = ROOT / "skills" / plugin["name"] / "SKILL.md"
        header = skill.read_text().split("---", 2)[1]
        self.assertIn(f'name: {plugin["name"]}\n', header)
        self.assertIn(f'version: "{plugin["version"]}"', header)
        latest = re.search(r"^## \[(.*?)\]", (ROOT / "CHANGELOG.md").read_text(), re.M)
        self.assertEqual(latest.group(1), plugin["version"])

    def test_release_zip_installs_and_runs(self):
        payload = build("HEAD")
        self.assertEqual(payload, build("HEAD"))
        with tempfile.TemporaryDirectory() as tmp, ZipFile(io.BytesIO(payload)) as archive:
            installed = Path(tmp) / ".agents/skills"
            expected = {
                "SKILL.md", "agents/openai.yaml", "scripts/check_punct.py", "scripts/check_scope.py",
                "LICENSE", "LICENSE-MIT", "NOTICE",
                "assets/apple-touch-icon.png",
                "assets/favicon-16.png",
                "assets/favicon-32.png",
                "assets/favicon.ico",
                "assets/mark.svg",

            }
            self.assertCountEqual(archive.namelist(), ["fencun-writing/" + name for name in expected])
            archive.extractall(installed)
            skill = installed / "fencun-writing"
            for name in expected:
                source = ROOT / (name if name in {"LICENSE", "LICENSE-MIT", "NOTICE"}
                                 else "skills/fencun-writing/" + name)
                committed = subprocess.check_output(["git", "show", f"HEAD:{source.relative_to(ROOT)}"], cwd=ROOT)
                self.assertEqual((skill / name).read_bytes(), committed, name)
            draft = Path(tmp) / "draft.md"
            for quote, status in [('“好”', 0), ('"好"', 1)]:
                with self.subTest(quote=quote):
                    draft.write_text(quote, encoding="utf-8")
                    run = subprocess.run([sys.executable, skill / "scripts/check_punct.py", draft],
                                         capture_output=True, text=True)
                    self.assertEqual(run.returncode, status, run.stderr)
