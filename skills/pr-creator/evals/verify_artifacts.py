#!/usr/bin/env python3
"""校验 pr-creator 补全后的远端 PR 状态。

用法：
    python evals/verify_artifacts.py <owner/repo> <PR编号>

示例：
    python evals/verify_artifacts.py owner/order-service 45

校验项（全部通过 `gh` 读取远端，不依赖本地 PR 副本）：
1. `gh pr view` 能读取 PR，且状态为 OPEN、非 draft；
2. 标题与正文均非空；
3. `gh pr checks` 退出码为 0（全部 CI 检查通过）。

本 Skill 不写本地 PR 副本，故不校验任何本地文件。

退出码：全部通过为 0；校验不通过为 1；参数错误或环境缺失为 2。
"""

from __future__ import annotations

import json
import subprocess
import sys


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(
            "用法：python evals/verify_artifacts.py <owner/repo> <PR编号>",
            file=sys.stderr,
        )
        return 2

    repo = argv[1].strip()
    pr = argv[2].strip()
    if "/" not in repo or not pr.isdigit():
        print("参数错误：repo 需形如 owner/repo，PR 编号需为正整数", file=sys.stderr)
        return 2

    print(f"[产物校验] pr-creator —— {repo} PR #{pr}")
    failures = 0

    try:
        viewed = _run(
            [
                "gh",
                "pr",
                "view",
                pr,
                "--repo",
                repo,
                "--json",
                "title,body,isDraft,state,url",
            ]
        )
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"  ✗ 无法执行 gh pr view：{exc}", file=sys.stderr)
        return 2

    if viewed.returncode != 0:
        print("  ✗ 无法读取远端 PR")
        output = (viewed.stdout + viewed.stderr).strip()
        if output:
            print(output)
        return 1

    try:
        data = json.loads(viewed.stdout)
    except json.JSONDecodeError:
        print("  ✗ gh pr view 输出不是合法 JSON", file=sys.stderr)
        return 2

    if data.get("state") != "OPEN":
        print(f"  ✗ PR 状态不是 OPEN：{data.get('state')}")
        failures += 1
    else:
        print("  ✓ PR 状态：OPEN")

    if data.get("isDraft"):
        print("  ✗ PR 仍为草稿，未转为可评审")
        failures += 1
    else:
        print("  ✓ PR 已转为可评审")

    if not str(data.get("title") or "").strip():
        print("  ✗ PR 标题为空")
        failures += 1
    else:
        print("  ✓ PR 标题非空")

    if not str(data.get("body") or "").strip():
        print("  ✗ PR 正文为空")
        failures += 1
    else:
        print("  ✓ PR 正文非空")

    try:
        checks = _run(["gh", "pr", "checks", pr, "--repo", repo])
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"  ✗ 无法执行 gh pr checks：{exc}", file=sys.stderr)
        return 2

    if checks.returncode == 0:
        print("  ✓ CI 检查全部通过")
    else:
        print("  ✗ CI 检查未全部通过")
        output = (checks.stdout + checks.stderr).strip()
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
