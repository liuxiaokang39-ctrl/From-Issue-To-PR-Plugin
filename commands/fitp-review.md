---
description: 阶段独立入口：只调用 conformance-reviewer 执行代码符合性审查；不带开发序号参数，由 Skill 从 dev-context 定位；不创建 workflow-active 标记、不激活 Hook
argument-hint: ""
---

本命令只调用 `conformance-reviewer`，按 `skills/conformance-reviewer/SKILL.md` 执行代码符合性审查。本命令是阶段独立入口，不创建流程启动标记、不激活 Hook。

- 命令不带开发序号参数；执行时由 Skill 从 `docs/dev-docs/*/dev-context.md` 定位开发序号（唯一候选直接使用，多个候选用 `AskUserQuestion` 确认，无候选时中断并提示改用 `/prompts:fitp-workflow`）。
- 阶段结束按统一提示语输出下一阶段命令：审查通过输出 `/prompts:fitp-test-plan`，不通过按 Skill 给出的去向输出 `/prompts:fitp-implement` 或 `/prompts:fitp-dev-doc`。
- 统一提示语：如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段。

```text
/prompts:fitp-test-plan
```
