#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""从指定提交生成可单独安装的分寸写作 ZIP。"""
import argparse
import io
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "skills/fencun-writing/SKILL.md": "SKILL.md",
    "skills/fencun-writing/agents/openai.yaml": "agents/openai.yaml",
    "skills/fencun-writing/scripts/check_punct.py": "scripts/check_punct.py",
    "LICENSE": "LICENSE",
    "LICENSE-MIT": "LICENSE-MIT",
    "NOTICE": "NOTICE",
}


def build(revision):
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"],
        cwd=ROOT, text=True,
    ).strip()
    files = FILES.copy()
    scope_script = "skills/fencun-writing/scripts/check_scope.py"
    # 旧标签的安装包早于局部改稿检查器，按目标提交决定是否收入。
    if subprocess.check_output(["git", "ls-tree", "--name-only", commit, "--", scope_script], cwd=ROOT):
        files[scope_script] = "scripts/check_scope.py"
    asset_root = "skills/fencun-writing/assets/"
    asset_paths = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", commit, "--", asset_root],
        cwd=ROOT, text=True,
    ).splitlines()
    for path in asset_paths:
        files[path] = "assets/" + path.removeprefix(asset_root)
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for source, destination in files.items():
            data = subprocess.check_output(["git", "show", f"{commit}:{source}"], cwd=ROOT)
            info = ZipInfo("fencun-writing/" + destination)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    return buffer.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--revision", default="HEAD")
    args = parser.parse_args()
    args.output.write_bytes(build(args.revision))
