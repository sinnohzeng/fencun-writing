#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""用同一模型逐题试写。只把写作方法和题目交给模型，判据留给读者。"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def answer(command, prompt):
    with tempfile.TemporaryDirectory() as workspace:
        result = subprocess.run(
            command, input=prompt, cwd=workspace, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
    events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    if result.returncode:
        errors = [event.get("message", "") for event in events if event["type"] == "error"]
        raise RuntimeError("\n".join(errors) or result.stderr.strip() or "试写进程退出")
    items = [event["item"] for event in events if event["type"] == "item.completed"]
    if any(item["type"] not in {"agent_message", "reasoning"} for item in items):
        raise RuntimeError("试写使用了工具，无法纳入本组对照")
    messages = [item["text"] for item in items if item["type"] == "agent_message"]
    if not messages or not messages[-1].strip() or not any(e["type"] == "turn.completed" for e in events):
        raise RuntimeError("未收到完整成稿")
    return messages[-1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path, help="含 id 和 prompt 的 JSON 数组")
    parser.add_argument("output", type=Path, help="另存一份试写结果")
    parser.add_argument("--model", required=True, help="本机 Codex 可用的模型名")
    parser.add_argument("--skill", action="append", type=Path, default=[],
                        help="技能正文，可再传入本题需要的参考文件。省略即为无技能组。")
    parser.add_argument("--case", action="append", default=[], help="只运行指定 id，可重复")
    args = parser.parse_args()
    cases = json.loads(args.cases.read_text(encoding="utf-8"))
    case_ids = [case["id"] for case in cases]
    if len(case_ids) != len(set(case_ids)) or set(args.case) - set(case_ids):
        parser.error("题目 id 重复或指定了不存在的 id")
    if args.output.exists():
        parser.error("结果文件已存在，请另选文件名")

    sources = [path.read_bytes() for path in args.skill]
    instructions = "\n\n".join(data.decode("utf-8") for data in sources)
    prefix = "按下面的写作方法处理文末用户的任务。\n\n" + instructions + "\n\n用户的任务\n" if sources else ""
    command = [
        "codex", "exec", "--ephemeral", "--ignore-user-config",
        "--disable", "plugins", "--disable", "shell_tool",
        "-c", "project_doc_max_bytes=0", "-c", 'web_search="disabled"',
        "-c", 'model_reasoning_effort="medium"', "-m", args.model,
        "-s", "read-only", "--skip-git-repo-check", "--json", "-",
    ]
    outputs = {}
    for case in cases:
        if not args.case or case["id"] in args.case:
            outputs[case["id"]] = answer(command, prefix + case["prompt"])
            print(case["id"], flush=True)
    record = {
        "model": args.model,
        "codex": subprocess.check_output(["codex", "--version"], text=True).strip(),
        "skill_sha256": [hashlib.sha256(data).hexdigest() for data in sources],
        "outputs": outputs,
    }
    with args.output.open("x", encoding="utf-8") as dest:
        json.dump(record, dest, ensure_ascii=False, indent=2)
        dest.write("\n")


if __name__ == "__main__":
    main()
