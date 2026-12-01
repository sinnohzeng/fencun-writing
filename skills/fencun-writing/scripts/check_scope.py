#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""逐行核对原稿与改稿，检查指定行段以外是否逐字保留。"""
import argparse
from pathlib import Path


def changes_outside(before, after, start, end):
    original = before.splitlines(keepends=True)
    edited = after.splitlines(keepends=True)
    if not 1 <= start <= end <= len(original):
        raise ValueError(f"授权行段必须在原稿的 1 至 {len(original)} 行之间")
    prefix = original[:start - 1]
    suffix = original[end:]
    if len(edited) < len(prefix) + len(suffix):
        return True
    if edited[:len(prefix)] != prefix:
        return True
    return bool(suffix and edited[-len(suffix):] != suffix)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path, help="原稿")
    parser.add_argument("after", type=Path, help="改稿")
    parser.add_argument("--lines", nargs=2, type=int, required=True, metavar=("起行", "止行"),
                        help="允许改动的原稿行号，从 1 数起，含首尾两行")
    args = parser.parse_args()
    try:
        changed = changes_outside(args.before.read_bytes(), args.after.read_bytes(), *args.lines)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    if changed:
        print("授权行段之外的文字或换行发生了变化。")
        return 1
    print("授权行段之外逐字一致。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
