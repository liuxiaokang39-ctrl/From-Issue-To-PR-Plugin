---
name: issue-writer
description: 需求确认阶段的 A2 子步骤：按开发序号读取 docs/dev-docs/<开发序号>/ 下已确认的 A 需求文档，请用户确认 Issue 正文，判断远端仓库类型并在远端创建 Issue，返回 Issue 链接与编号；不调用 spec-manager、不写本地留档、不分配开发序号或分支。仅在用户显式调用本 Skill（如 `$issue-writer`）、由 `/prompts:fitp-workflow` 调度、由 `/prompts:fitp-issueWriter` 调用或由 requirement-confirmer 调用时使用，不得因对话中出现相关关键词自动触发。
compatibility: python3.12+；依赖 git 与 gh CLI（GitHub CLI），执行时需要 git 与 gh 可用并已登录认证。
metadata:
  author: XK_XK
  version: 4.0
---

# issue-writer

把 A 阶段已确认的需求转成一份可评审的远端 Issue，并返回 Issue 链接与编号，供 `requirement-confirmer` 继续调用 `spec-manager`。本 Skill 只负责 A2，不负责需求确认、开发信息分配与本地留档。

## 适用场景

- 适用：仅在用户显式调用本 Skill（如 `$issue-writer`）、由 `/prompts:fitp-workflow` 调度或由 `requirement-confirmer` 调用时使用；适用于 A 需求文档已确认，需要整理 Issue 正文、确认远端仓库类型并创建远端 Issue 的场景。
- 不适用：需求尚未确认（由 `requirement-confirmer` 处理）；开发序号、分支与工作区分配（由 `spec-manager` 处理）；Issue 的评审讨论；Issue 本地留档（本版本不产生产物）。

## 必要前提

1. **开发序号可确定**：开发序号由调用方传入，或从 `docs/dev-docs/*/dev-context.md` 定位（唯一候选直接使用，多个候选时用 `AskUserQuestion` 确认，无候选时中断并提示改用 `/prompts:fitp-workflow`）；无法确定时中断（`DEV_ID_UNKNOWN`）。
2. **A 需求文档已确认**：存在 `docs/dev-docs/<开发序号>/<title>-requirement.md`，且已经用户确认；不满足时中断；由用户显式调用 `$requirement-confirmer` 补齐并确认 A 需求文档后重新执行本阶段（`INPUT_INVALID`）。
3. **远端仓库类型可判断**：能确认项目远端是主仓库还是 fork 仓库；无法判断或没有远端仓库时，须先用 `AskUserQuestion` 向用户提问，选项至少包含「主仓库」「fork 仓库」「没有远端仓库」（`REPO_UNKNOWN`）。
4. **gh CLI 可用**：执行 `gh auth status` 能确认已登录认证；未安装或未认证时，用 `AskUserQuestion` 向用户提问，选项为「安装/认证后重试」「暂不创建」（`AUTH_FAILED`）。

## 执行约束

- 必须：只写用户确认过的需求，不添加未经确认的需求、字段或章节（奥卡姆剃刀）。
- 必须：Issue 正文先经 `AskUserQuestion` 确认，选项为「确认并创建 Issue」「需要修改」「暂不创建」；用户确认后才创建。
- 必须：只读取 A 需求文档，不再重复确认需求清单、期望行为与期望结果。
- 必须：创建 Issue 前判断主仓库 / fork：主仓库 → 在主仓库创建；fork 仓库 → 在被 fork 的仓库创建；无法判断时先询问用户。
- 必须：开发规范（`docs/dev-standards/`）、开发上下文登记文件（`docs/dev-docs/<开发序号>/dev-context.md`）与 `<开发序号>` 目录只读。
- 必须：凡需要向用户提问或确认的环节（Issue 正文、远端仓库类型、认证失败处理、创建失败处理），一律使用 `AskUserQuestion`（或同类选项式接口）给出可选方案，禁止只以纯文本开放式提问；用户可通过「Other」补充选项之外的内容。唯一例外为流程启动时由入口输出的「请描述本次开发计划的需求」。
- 禁止：调用 `spec-manager`；分配或确认开发序号；创建 / 切换 / 删除分支；写入 `docs/dev-docs/`；生成 Issue 本地留档或任何本地副本。
- 禁止：把已被推翻、已过时的旧需求写入 Issue——Issue 只包含 A 需求文档中的最新需求。
- 只能修改：通过 `gh issue create` 在已确认的远端仓库创建 Issue；不写入本地文件。

**参考文件**：本 Skill 附带三份参考材料，此处仅**显式声明其存在**，不展开其正文：

- `assets/issue-template.md`（Issue 正文结构模板）：**仅在整理 Issue 正文时**读取该文件内容并据其结构撰写；
- `references/GitHub-CLI.md`（gh 命令参考，含 `gh issue create`、`gh issue view`）：**仅在创建 Issue、需要使用 gh 命令时**读取；
- `references/GitHub-submit.md`（git 提交规范与 Git 安全约束）：**仅在创建 Issue、需要进行 git 操作时**读取。

## 工作流程

### 1. 读取 A 需求文档并整理 Issue 正文

读取 `docs/dev-docs/<开发序号>/<title>-requirement.md`，按 `assets/issue-template.md` 整理 Issue 正文：

- 标题取自 A 需求文档标题；
- 正文只包含已确认的范围边界、背景与目标、需求与验收标准；
- 不添加 A 需求文档之外的字段或章节。

A 需求文档缺失或内容为空时中断；由用户显式调用 `$requirement-confirmer` 补齐并确认 A 需求文档后重新执行本阶段（`INPUT_INVALID`）。

### 2. 请用户确认 Issue 正文

用 `AskUserQuestion` 请用户确认 Issue 正文，选项为「确认并创建 Issue」「需要修改」「暂不创建」：

- 「需要修改」→ 按用户意见修改后再次确认；
- 「暂不创建」→ 结束本阶段，不创建 Issue，返回 `status: failed` 与 `USER_CANCELLED`；
- 「确认并创建 Issue」→ 进入第 3 步。

### 3. 判断远端仓库类型

用 `git remote -v` 与 `gh repo view --json isFork,parent` 判断：

- **主仓库** → 在主仓库创建 Issue；
- **fork 仓库** → 在被 fork 的仓库创建 Issue；
- **无法判断 / 没有远端** → 用 `AskUserQuestion` 询问用户（「主仓库」「fork 仓库」「没有远端仓库」）；选择「没有远端仓库」时中断，不创建 Issue（`REPO_UNKNOWN`）。

仓库类型确定后，进入第 4 步。

### 4. 创建远端 Issue

用 `gh issue create` 创建 Issue（必要时使用 `--repo <目标仓库>` 指定 fork 场景的目标仓库）：

- 成功 → 从返回内容取得 Issue 链接与编号；
- 失败 → 重试一次；仍失败则中断并保留原始报错（`CREATE_FAILED`）。

### 5. 校验并返回

逐项检查以下内容：

- 远端 Issue 已创建，并取得 Issue 链接与编号；
- Issue 正文只包含 A 需求文档中已确认的最新需求；
- 未调用 `spec-manager`、未分配开发序号、未创建或切换分支；
- 未写入 `docs/dev-docs/` 或任何本地文件。

全部检查通过后返回 Issue 链接与编号并结束本阶段；任一项不通过时回到对应步骤修正。

## 输入 / 输出

```text
issue_writer(
  开发序号: string,                     // 必填：由调用方传入，或从 docs/dev-docs/*/dev-context.md 定位
  需求文档: string,                     // 必填：docs/dev-docs/<开发序号>/<title>-requirement.md
  远端仓库类型: "main" | "fork" | null, // 可选：无法判定时先用 AskUserQuestion 向用户提问
) -> SkillResult

SkillResult {
  status: "success" | "failed",
  artifacts: string[],        // 远端 Issue 地址
  issue: {
    编号: number,
    链接: string,
    标题: string
  } | null,
  errors: SkillError[]
}

SkillError {
  code: string,               // 与「失败处理」的错误码一一对应
  message: string,
  recoverable: boolean
}
```

## 失败处理

| 失败场景 | 判定条件 | 处理动作 |
| --- | --- | --- |
| 开发序号无法确定 | 调用方未传入开发序号，且 `docs/dev-docs/*/dev-context.md` 不存在或多个无法确认 | 中断；用 `AskUserQuestion` 确认开发序号，或提示改用 `/prompts:fitp-workflow`（`DEV_ID_UNKNOWN`） |
| A 需求文档缺失 | `docs/dev-docs/<开发序号>/<title>-requirement.md` 不存在，或内容为空 | 中断；由用户显式调用 `$requirement-confirmer` 补齐并确认 A 需求文档后重新执行本阶段（`INPUT_INVALID`） |
| 用户暂不创建 | 用户在 Issue 正文确认时选择「暂不创建」 | 结束本阶段，不创建 Issue；返回 `USER_CANCELLED`（`USER_CANCELLED`） |
| gh 认证失败 | `gh auth status` 未认证，或 `gh issue create` 因认证报错 | 中断并保留原始报错；用 `AskUserQuestion` 询问用户选择「安装/认证后重试」或「暂不创建」（`AUTH_FAILED`） |
| `gh issue create` 失败 | 命令非零退出、网络或权限错误 | 重试一次；仍失败则中断，保留原始报错，提示用户改为手动创建（`CREATE_FAILED`） |
| 远端仓库类型无法判断 | 无法确认主仓库或 fork，或没有远端仓库 | 中断；用 `AskUserQuestion` 询问目标仓库后再执行（`REPO_UNKNOWN`） |

## 示例

### 示例 1：确认正文并创建 Issue（成功）

输入：

```text
开发序号：12
需求文档：docs/dev-docs/12/recent-operations-requirement.md
远端仓库类型：main
```

关键步骤：读取 A 需求文档并整理正文 → `AskUserQuestion` 确认「确认并创建 Issue」→ 判断为主仓库 → `gh issue create` 成功，得到 Issue #12 → 返回链接与编号。

输出：

```text
status: success
artifacts: ["https://github.com/<owner>/From-Issue-To-PR-Skill/issues/12"]
issue: {
  编号: 12,
  链接: "https://github.com/<owner>/From-Issue-To-PR-Skill/issues/12",
  标题: "登录成功后展示最近一周的操作记录"
}
errors: []
```

### 示例 2：远端仓库类型无法判断（失败）

输入：

```text
开发序号：13
需求文档：docs/dev-docs/13/csv-export-requirement.md
远端仓库类型：null
```

输出：

```text
status: failed
artifacts: []
issue: null
errors: [
  { code: "REPO_UNKNOWN", message: "无法判断主仓库或 fork，已暂停", recoverable: true }
]
处理动作：中断；用 `AskUserQuestion` 询问「主仓库」「fork 仓库」「没有远端仓库」后再执行
```
