---
description: 阶段独立入口：只调用 pr-creator 提交 PR；不带开发序号参数，由 Skill 从 dev-context 定位；不创建 workflow-active 标记、不激活 Hook
argument-hint: ""
---

本命令只调用 `pr-creator`，按 `skills/pr-creator/SKILL.md` 补全 PR 标题与正文并转为可评审。本命令是阶段独立入口，不创建流程启动标记、不激活 Hook。

- 命令不带开发序号参数；开发序号由 Skill 从 `docs/dev-docs/*/dev-context.md` 定位，定位规则见 `skills/pr-creator/SKILL.md`。
- 本阶段完成后只汇报，不输出下一阶段命令。
