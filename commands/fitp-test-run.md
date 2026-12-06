---
description: 阶段独立入口：只调用 test-runner 执行测试；不带开发序号参数，由 Skill 从 dev-context 定位；不创建 workflow-active 标记、不激活 Hook
argument-hint: ""
---

本命令只调用 `test-runner`，按 `skills/test-runner/SKILL.md` 执行三层测试。本命令是阶段独立入口，不创建流程启动标记、不激活 Hook。

- 命令不带开发序号参数；开发序号由 Skill 从 `docs/dev-docs/*/dev-context.md` 定位，定位规则见 `skills/test-runner/SKILL.md`。
- 阶段结束按统一提示语输出下一阶段命令：测试通过输出 `/prompts:fitp-workflow -devId=<开发序号> -stage=ci`（也可使用等价独立命令 `/prompts:fitp-ci`），失败按 Skill 给出的回流目标输出 `/prompts:fitp-test-plan` 或 `/prompts:fitp-dev-doc`。
- 统一提示语：如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段。

```text
/prompts:fitp-workflow -devId=<开发序号> -stage=ci
```
