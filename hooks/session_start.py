#!/usr/bin/env python3
"""SessionStart hook：流程显式启动后，向会话注入本插件的工作流定位信息。

未通过 `/prompts:fitp-workflow` 启动流程（或启动标记已过期）时不注入任何内容。
"""

from __future__ import annotations

import sys
from pathlib import Path

import _hooklib as lib

_STAGES = (
    "A 需求确认（requirement-confirmer）→ A2 创建 Issue（issue-writer）"
    "→ B/C 状态流转流程图与开发文档（dev-doc-writer）→ D 任务拆分（task-planner）"
    "→ E 编码实现（implementer）→ E2 代码符合性审查（conformance-reviewer）"
    "→ F 测试流程与资源（test-planner）"
    "→ G/H/J/R1/K 执行测试（test-runner）→ I 项目文档同步（project-doc-sync）"
    "→ L/M CI 测试（ci-runner）→ N 提交 PR（pr-creator）"
)


def _recent_indexes(project_dir: Path, limit: int = 3) -> list[str]:
    root = project_dir / lib.DEV_DOCS_REL
    if not root.is_dir():
        return []
    dirs = sorted(
        (path for path in root.iterdir() if path.is_dir() and path.name != ".pending"),
        key=lambda p: p.name,
    )
    return [path.name for path in dirs[-limit:]]


def main() -> int:
    project_dir = Path.cwd()
    if not lib.workflow_started(project_dir):
        return 0
    lines = [
        "【from-issue-to-pr 插件】业务链路含 11 个阶段 Skill：",
        _STAGES,
        "spec-manager 是管理角色、不占阶段序号：流程启动时调用一次检查并维护开发规范；requirement-confirmer 确认 A 需求文档后调用一次，一次性分配开发序号、分支与开发项目目录工作区，并把 .pending 需求文档迁移到开发序号目录。",
        "开发规范与 docs/dev-docs/<开发序号>/dev-context.md 只由 spec-manager 写入；其他 Skill 只读规范、只按登记值执行，禁止自行分配序号或创建分支。",
        "产物统一落在 docs/dev-docs/<开发序号>/；A 阶段先写 docs/dev-docs/.pending/<title>-requirement.md，由 spec-manager 在分配开发信息时迁移。",
        "固定入口命令共 2 条：/prompts:fitp-workflow（全流程 / 阶段续跑）与 /prompts:fitp-issueWriter（仅需求确认并创建 Issue）。",
        "无参数启动：先做启动检查，再输出「请描述本次开发计划的需求」，随后进入 A 阶段；携带 Issue 链接启动：跳过需求询问，直接复用该 Issue。",
        "阶段续跑：/prompts:fitp-workflow -devId=<n> -stage=<下一阶段>；失败回流用 -reStage=<implement|dev-doc|test-plan|test-run|ci>，代码符合性审查（review）不通过时按用户选择回流 implement 或 dev-doc；续跑不重跑启动检查、不再询问需求。",
        "单阶段也可直接调用对应 Skill（如 $requirement-confirmer）；阶段结束按提示复制续跑命令到新对话继续。",
    ]
    recent = _recent_indexes(project_dir)
    if recent:
        lines.append(f"已有开发序号目录：{', '.join(recent)}（沿用同一序号继续推进）。")
    lib.emit_context("SessionStart", "\n".join(lines))
    return 0


if __name__ == "__main__":
    lib.configure_stdio()
    sys.exit(main())
