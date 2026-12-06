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
    "→ G/H/J/R1/K 执行测试（test-runner）"
    "→ L/M CI 测试（ci-runner）→ N 提交 PR（pr-creator）"
)


def _recent_indexes(project_dir: Path, limit: int = 3) -> list[str]:
    root = project_dir / lib.DEV_DOCS_REL
    if not root.is_dir():
        return []
    dirs = sorted(
        (path for path in root.iterdir() if path.is_dir()),
        key=lambda p: p.name,
    )
    return [path.name for path in dirs[-limit:]]


def main() -> int:
    project_dir = Path.cwd()
    if not lib.workflow_started(project_dir):
        return 0
    lines = [
        "【from-issue-to-pr 插件】业务链路阶段 Skill：",
        _STAGES,
        "project-doc-sync 是独立步骤，不在主链路中：需要同步项目文档时使用 /prompts:fitp-doc-sync，不要求测试报告已通过。",
        "spec-manager 是管理角色、不占阶段序号：流程启动时调用一次检查并维护开发规范，再预分配开发序号并创建 docs/dev-docs/<开发序号>/ 骨架；requirement-confirmer 确认 A 需求文档后调用一次，分配分支与开发项目目录工作区并写 dev-context.md。",
        "开发规范与 docs/dev-docs/<开发序号>/dev-context.md 只由 spec-manager 写入；其他 Skill 只读规范、只按登记值执行，禁止自行分配序号或创建分支。",
        "产物统一落在 docs/dev-docs/<开发序号>/；A 需求文档由 requirement-confirmer 直接写入 docs/dev-docs/<开发序号>/<title>-requirement.md。",
        "入口命令：/prompts:fitp-workflow（全流程 / 阶段续跑）、/prompts:fitp-issueWriter（按 -devId 创建 Issue）与 10 个阶段独立命令（fitp-requirement / fitp-dev-doc / fitp-task / fitp-implement / fitp-review / fitp-test-plan / fitp-test-run / fitp-doc-sync / fitp-ci / fitp-pr）。",
        "无参数启动：先做启动检查，再确认开发序号并创建序号目录，随后输出「请描述本次开发计划的需求」；携带 Issue 链接启动：同样先确认序号，再跳过需求询问复用该 Issue。",
        "阶段续跑：/prompts:fitp-workflow -devId=<n> -stage=<下一阶段>；失败回流用 -reStage=<implement|dev-doc|test-plan|test-run>，代码符合性审查（review）不通过时按用户选择回流 implement 或 dev-doc；续跑不重跑启动检查、不再询问需求。",
        "单阶段也可直接调用对应 Skill 或阶段独立命令；阶段结束统一提示：如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段。",
    ]
    recent = _recent_indexes(project_dir)
    if recent:
        lines.append(f"已有开发序号目录：{', '.join(recent)}（沿用同一序号继续推进）。")
    lib.emit_context("SessionStart", "\n".join(lines))
    return 0


if __name__ == "__main__":
    lib.configure_stdio()
    sys.exit(main())
