---
description: 阶段独立入口：只调用 test-planner 执行测试流程编写与资源准备；不带开发序号参数，由 Skill 从 dev-context 定位；不创建 workflow-active 标记、不激活 Hook
argument-hint: ""
---

本命令只调用 `test-planner`，按 `skills/test-planner/SKILL.md` 执行测试流程编写与资源准备。本命令是阶段独立入口，不创建流程启动标记、不激活 Hook。

- 命令不带开发序号参数；开发序号由 Skill 从 `docs/dev-docs/*/dev-context.md` 定位，定位规则见 `skills/test-planner/SKILL.md`。
- 阶段结束按统一提示语输出下一阶段命令；如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段。

```text
/prompts:fitp-test-run
```
