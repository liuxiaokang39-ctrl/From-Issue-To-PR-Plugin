#!/usr/bin/env python3
"""校验 ci-runner 执行后的开发上下文与远端 CI 状态。

用法：
    python evals/verify_artifacts.py <开发序号目录> [PR编号]

示例：
    python evals/verify_artifacts.py docs/dev-docs/001
    python evals/verify_artifacts.py docs/dev-docs/001 45

校验项：
1. `dev-context.md` 存在，且登记的分支名非空、非占位；
2. 给定 PR 编号时，`gh pr checks <PR编号>` 退出码为 0（全部 CI 检查通过）。

本 Skill 不产出本地 CI 报告，故不校验任何报告文件。

退出码：全部通过为 0；校验不通过为 1；参数错误或环境缺失为 2。
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

_CONTEXT_FILE = "dev-context.md"
_BRANCH_RE = re.compile(r"^\s*[-*]\s*分支名\s*[:：]\s*(.+?)\s*$")


def _branch_name(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""
    for line in text.splitlines():
        match = _BRANCH_RE.match(line)
        if match:
            return match.group(1).strip()
    return ""


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print("用法：python evals/verify_artifacts.py <开发序号目录> [PR编号]", file=sys.stderr)
        return 2

    root = Path(argv[1])
    if not root.is_dir():
        print(f"开发序号目录不存在：{root}", file=sys.stderr)
        return 2

    print(f"[产物校验] ci-runner —— {root}")
    failures = 0

    context_path = root / _CONTEXT_FILE
    branch = _branch_name(context_path)
    if not context_path.is_file():
        print(f"  ✗ 缺少开发上下文登记文件：{context_path}")
        failures += 1
    elif not branch or branch.startswith("<"):
        print("  ✗ 登记文件缺少有效分支名")
        failures += 1
    else:
        print(f"  ✓ 登记分支：{branch}")

    if len(argv) == 3:
        pr = argv[2].strip()
        if not pr.isdigit():
            print(f"PR 编号必须为正整数：{pr}", file=sys.stderr)
            return 2
        print(f"  · 校验远端 CI：PR #{pr}")
        try:
            completed = subprocess.run(
                ["gh", "pr", "checks", pr],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"  ✗ 无法执行 gh pr checks：{exc}", file=sys.stderr)
            return 2
        output = (completed.stdout + completed.stderr).strip()
        if completed.returncode == 0:
            print("  ✓ CI 检查全部通过")
        else:
            print("  ✗ CI 检查未全部通过")
            if output:
                print(output)
            failures += 1

    print()
    if failures:
        print(f"结果：失败（{failures} 项）")
        return 1
    print("结果：通过")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
