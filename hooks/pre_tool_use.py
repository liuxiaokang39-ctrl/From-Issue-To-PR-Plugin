#!/usr/bin/env python3
"""PreToolUse hook：拦截不可逆的 git / gh 命令。

未通过 `/prompts:fitp-workflow` 显式启动流程时直接放行，不干预任何工具调用。

管理产物（开发规范、开发序号目录、dev-context.md、分支）的独占写入约束改由各
Skill 的 SKILL.md 约束，不再依赖授权锁；本 hook 只拦截会造成不可逆损失的命令。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import _hooklib as lib

_RULES: tuple[tuple[str, str], ...] = (
    (r"git\s+push\b[^\n|;&]*(?:--force\b|--force-with-lease\b|\s-f\b)",
     "检测到强制推送，可能覆盖远端他人提交"),
    (r"git\s+reset\s+--hard\b", "git reset --hard 会丢弃未提交改动"),
    (r"git\s+clean\b[^\n|;&]*-[a-zA-Z]*f", "git clean -f 会删除未跟踪文件"),
    (r"git\s+branch\s+(?:-D\b|--delete\s+--force\b)", "强制删除分支不可恢复"),
    (r"git\s+checkout\s+--\s+\.", "git checkout -- . 会丢弃全部未提交改动"),
    (r"git\s+restore\s+--\s+", "git restore -- 会丢弃未提交改动"),
    (r"gh\s+pr\s+merge\b[^\n|;&]*--admin\b", "绕过分支保护强制合并 PR"),
    (r"gh\s+repo\s+delete\b", "删除远端仓库不可恢复"),
)


def main() -> int:
    event = lib.read_event()
    project_dir = Path(event.get("cwd") or Path.cwd())
    if not lib.workflow_started(project_dir):
        return 0

    if str(event.get("tool_name") or "") != "Bash":
        return 0
    command = str((event.get("tool_input") or {}).get("command") or "")
    if not command:
        return 0

    for pattern, reason in _RULES:
        if re.search(pattern, command):
            lib.emit(
                "PreToolUse",
                {
                    "permissionDecision": "deny",
                    "permissionDecisionReason": (
                        f"{reason}。该命令被 from-issue-to-pr 插件拦截，"
                        "如确需执行，请用户本人手工运行。"
                    ),
                },
            )
            return 0
    return 0


if __name__ == "__main__":
    lib.configure_stdio()
    sys.exit(main())
