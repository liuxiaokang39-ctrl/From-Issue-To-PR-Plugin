---
description: 独立创建 Issue 入口：按 -devId 读取 docs/dev-docs/<开发序号>/ 下已确认的 A 需求文档，仅调用 issue-writer 创建远端 Issue；不调用 spec-manager、不创建 workflow-active 标记
argument-hint: "-devId=<开发序号>"
---

本命令只调用 `issue-writer`，按 `skills/issue-writer/SKILL.md` 用已确认的 A 需求文档创建远端 Issue。本命令是独立入口，与全流程入口隔离，不创建流程启动标记、不激活 Hook。

- 输入：`$ARGUMENTS` 必须包含 `-devId=<开发序号>`；缺失、非正整数或混入多余内容时拒绝执行并提示正确用法。
- 先校验 `docs/dev-docs/<开发序号>/` 存在，且其中存在已确认的 A 需求文档 `<title>-requirement.md`；不满足时中断并提示先执行 `/prompts:fitp-requirement` 或 `/prompts:fitp-workflow`。
- 再调用 `issue-writer`：读取该 A 需求文档，确认 Issue 正文、判断远端仓库类型并用 `gh issue create` 创建远端 Issue，取得 Issue 链接与编号。
- 禁止：调用 `spec-manager`；分配或确认开发序号；创建 / 切换分支；写入 `docs/dev-docs/`；生成 Issue 本地留档或本地副本；创建流程启动标记。
- 产物：远端 Issue 链接 + 编号。
- 本命令完成后只汇报 Issue 链接与编号，不输出下一阶段命令。
