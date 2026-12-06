---
description: 阶段独立入口：只调用 requirement-confirmer 执行需求确认阶段；不带开发序号参数，由 Skill 从 dev-context 定位；不创建 workflow-active 标记、不激活 Hook
argument-hint: ""
---

本命令只调用 `requirement-confirmer`，按 `skills/requirement-confirmer/SKILL.md` 执行需求确认阶段。本命令是阶段独立入口，不创建流程启动标记、不激活 Hook。

- 命令不带开发序号参数；开发序号由 Skill 从 `docs/dev-docs/*/dev-context.md` 定位，定位规则见 `skills/requirement-confirmer/SKILL.md`。
- 阶段结束按统一提示语输出下一阶段命令；如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段。

```text
/prompts:fitp-dev-doc
```
