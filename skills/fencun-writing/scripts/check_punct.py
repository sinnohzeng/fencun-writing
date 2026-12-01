#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Sinnoh
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
"""查中文稿里的破折号、直引号和直角引号。

用法：python3 check_punct.py [文件或目录 ...]
不给参数时查当前目录下的 Markdown 文件。代码块、行内代码和网址跳过。
有发现时逐条输出“文件:行:列 说明”，退出码为 1；没有发现时退出码为 0。
"""

import re
import sys
from pathlib import Path

CJK = "　-〿㐀-鿿＀-￯"
RULES = [
    (re.compile("—+"), "破折号"),
    (re.compile("(?<![0-9])–|–(?![0-9])"), "破折号"),
    (re.compile("[「」『』]"), "直角引号"),
    (re.compile(f"(?<=[{CJK}])[\"']|[\"'](?=[{CJK}])"), "直引号"),
]
FENCE = re.compile(r"^\s*(```|~~~)")
SKIP = re.compile(r"`[^`]*`|https?://\S+")


def check(path):
    found = []
    in_fence = False
    for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        text = SKIP.sub(lambda m: " " * len(m.group()), line)
        hits = sorted((m.start() + 1, label) for pattern, label in RULES for m in pattern.finditer(text))
        found.extend(f"{path}:{no}:{col} {label}" for col, label in hits)
    return found


def targets(args):
    for arg in args or ["."]:
        root = Path(arg)
        if root.is_dir():
            for f in sorted(root.rglob("*.md")):
                if not any(part.startswith(".") for part in f.relative_to(root).parts):
                    yield f
        else:
            yield root


def main():
    found = [hit for f in targets(sys.argv[1:]) for hit in check(f)]
    if found:
        print("\n".join(found))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
