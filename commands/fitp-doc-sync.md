---
description: 独立步骤入口：只调用 project-doc-sync 同步项目文档；不带开发序号参数，由 Skill 从 dev-context 定位；不创建 workflow-active 标记、不激活 Hook
argument-hint: ""
---

本命令只调用 `project-doc-sync`，按 `skills/project-doc-sync/SKILL.md` 同步项目文档。本命令是独立步骤入口，不创建流程启动标记、不激活 Hook；`project-doc-sync` 不在主链路中，可在需要时单独执行。

- 命令不带开发序号参数；开发序号由 Skill 从 `docs/dev-docs/*/dev-context.md` 定位，定位规则见 `skills/project-doc-sync/SKILL.md`。
- 本阶段完成后只汇报，不输出下一阶段命令。
