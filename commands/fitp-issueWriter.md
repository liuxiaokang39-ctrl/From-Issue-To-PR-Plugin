---
description: 独立需求确认入口：用 requirement-confirmer 收敛需求并写 A 需求文档，再由 issue-writer 创建远端 Issue；不调用 spec-manager、不分配开发序号、不写 Issue 本地留档；之后可用 /prompts:fitp-workflow <Issue链接> 续接全流程
argument-hint: "[需求描述]"
---

本命令串联 `requirement-confirmer`（A 阶段需求确认）与 `issue-writer`（A2 创建 Issue），只产出 A 需求文档与远端 Issue。本命令是独立入口，与全流程入口隔离，且不创建流程启动标记、不激活 Hook。

- 用户输入：`$ARGUMENTS`（需求描述；缺失时先用 `AskUserQuestion` 询问）
- 先调用 `requirement-confirmer`：按 `skills/requirement-confirmer/SKILL.md` 的提问规则，先确认本期做什么 / 不做什么，再逐项确认具体需求、期望行为与期望结果，确认短名后写入 `docs/dev-docs/.pending/<title>-requirement.md`
- `requirement-confirmer` 的「是否创建 Issue」询问在本命令中固定为「创建 Issue」，不再单独向用户询问
- 再调用 `issue-writer`：按 `skills/issue-writer/SKILL.md` 确认 Issue 正文、判断远端仓库类型并用 `gh issue create` 创建远端 Issue，取得 Issue 链接与编号
- Issue 创建成功后立即结束；本命令显式覆盖两个 Skill 中「调用 spec-manager 分配开发信息」与「需求文档迁移」两步，A 需求文档保留在 `docs/dev-docs/.pending/`，供后续全流程续接时由 spec-manager 迁移
- 禁止：调用 `spec-manager`；分配或确认开发序号；创建 / 切换分支；写入 `docs/dev-docs/<开发序号>/`；生成 Issue 本地留档或本地副本
- 产物：远端 Issue 链接 + 用户确认的 A 需求文档（`docs/dev-docs/.pending/<title>-requirement.md`）
- 结束提示固定为：「可新开对话发送 `/prompts:fitp-workflow <Issue链接>` 续接全流程」
