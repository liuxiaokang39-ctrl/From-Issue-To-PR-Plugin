---
name: pr-creator
description: 提交 PR 阶段（阶段 N）：读取开发上下文登记文件、A 需求文档 / Issue、开发文档与测试报告，复用 ci-runner 已创建的同一个草稿 PR，确认 PR 语言后补全标题与正文，用 gh pr ready 转为可评审，并以远端 PR 与 gh pr checks 完成校验；不新建 PR、不合并 main、不写本地 PR 副本。仅在用户显式调用本 Skill（如 `$pr-creator`）或由 `/prompts:fitp-workflow` 调度时使用，不得因对话中出现相关关键词自动触发。
compatibility: python3.12+；依赖 git 与 gh CLI（GitHub CLI），执行时 git 与 gh 须可用且 `gh auth status` 已登录认证，并具备编辑 PR、查看 CI 检查的权限。
metadata:
  author: XK_XK
  version: 2.0
---

# pr-creator

把 `ci-runner` 已创建并通过 CI 的草稿 PR，补全为按 GitHub 社区规范书写的可评审 PR。本 Skill 只负责 N 阶段：不改动代码、不新建 PR、不合并 `main`、不写本地 PR 副本。

## 适用场景

- 适用：仅在用户显式调用本 Skill（如 `$pr-creator`）或由 `/prompts:fitp-workflow` 调度时使用；适用于 CI 已通过、草稿 PR 已存在，需要确认 PR 语言、补全标题与正文并转为可评审的场景。
- 不适用：CI 尚未通过或草稿 PR 不存在（回到 `ci-runner`）；代码实现、测试、项目文档同步（由对应阶段 Skill 处理）；PR 评审讨论与执行合并（本 Skill 只请求评审，不合并 PR）。

## 必要前提

1. **CI 草稿 PR 已存在且通过**：能按登记分支找到 `ci-runner` 创建的打开草稿 PR，且 `gh pr checks <PR编号>` 显示全部检查通过；不满足时中断，回到 `ci-runner`（`CI_NOT_READY`）。
2. **开发信息已登记**：分支名、项目根目录与开发序号取自 `docs/dev-docs/<开发序号>/dev-context.md`，独立调用时从 `docs/dev-docs/*/dev-context.md` 定位开发序号（唯一候选直接使用，多个候选用 `AskUserQuestion` 确认，无候选时中断并提示改用 `/prompts:fitp-workflow`）；登记文件缺失或不一致时中断；由用户显式调用 `$spec-manager` 补齐登记信息后重新执行本阶段（`CONTEXT_MISSING`）。执行前用 `git branch --show-current` 检查当前分支是否为登记「分支名」；不是时切换到该分支，切换失败则中断并报告（`BRANCH_MISMATCH`）。
3. **PR 内容来源齐备**：`docs/dev-docs/<开发序号>/` 下存在 A 需求文档 `<title>-requirement.md`、开发文档 `<title>-dev-doc.md` 与 `test-report/test-report.md`（或远端 Issue 链接可读取）；缺失时用 `AskUserQuestion` 向用户询问后再写，不得写成未确认内容（`DOCS_MISSING`）。
4. **git 与 gh 可用**：`git status` 与 `gh auth status` 均能成功执行；不满足时中断并保留原始报错（`GIT_UNAVAILABLE`）。

## 执行约束

- 必须：只复用 `ci-runner` 创建的同一个草稿 PR；禁止新建 PR、关闭 PR 或另建分支。
- 必须：PR 标题与正文的语言须先用 `AskUserQuestion` 向人类确认（选项至少包含「中文」「英文」，用户可通过「Other」指定其他语言），并按确认的语言撰写；未确认语言时不得编辑 PR。
- 必须：PR 标题与正文一律取自 `docs/` 下对应序号的文件与真实 diff，不自行编造、不引入 docs 之外的信息。
- 必须：补全标题与正文后，才可用 `gh pr ready` 把同一个 PR 转为可评审；CI 未全部通过时不得转为可评审。
- 必须：奥卡姆剃刀——只补全标题与正文、执行 `gh pr ready`，不做代码改动、重构或「顺手改进」。
- 必须：只通过远端 PR 与 `gh pr checks` 校验结果；禁止写入本地 PR 副本、禁止把 PR 内容复制到 `docs/dev-docs/`。
- 必须：开发规范（`docs/dev-standards/`）只读；开发序号、分支名、项目根目录与工作区一律取自 `docs/dev-docs/<开发序号>/dev-context.md`，只按登记值执行。
- 禁止：合并 PR、使用 `gh pr merge --admin`、修改 `main`、跳过 / 禁用 / 忽略 CI 检查，或虚构 CI 结果。
- 禁止：修改业务代码、测试代码、开发文档、流程图与开发上下文登记文件。
- 必须：凡需要向人类提问或确认的环节（PR 语言、内容来源缺失、失败处理去向），一律使用 `AskUserQuestion`（或同类选项式接口）给出可选方案，禁止只以纯文本开放式提问；人类可通过「Other」补充选项之外的内容。唯一例外为流程启动时由入口输出的「请描述本次开发计划的需求」。
- 只能修改：远端 PR 的标题与正文，以及 PR 的可评审状态；不修改本地文件。

**参考文件**：本 Skill 附带下列文件，此处仅**显式声明其存在**，不展开其正文：

- `references/GitHub-CLI.md`（gh 命令参考，含 `gh pr edit`、`gh pr ready`、`gh pr checks`）：**仅在编辑 PR、转为可评审与查看 CI 结果时**读取；
- `references/GitHub-submit.md`（Conventional Commits 规范与 Git 安全约束）：**仅在需要执行 git 命令时**读取；
- `evals/verify_artifacts.py`（校验远端 PR 的标题、正文、可评审状态与 CI 结果）：**仅在第 5 步校验时**调用。

## 工作流程

### 1. 读取开发信息与 PR 内容来源

- 从 `docs/dev-docs/<开发序号>/dev-context.md` 读取开发序号、分支名与项目根目录，并按登记分支自检切换；
- 读取 A 需求文档 `<title>-requirement.md`、开发文档 `<title>-dev-doc.md`、`test-report/test-report.md`；存在 Issue 时读取 Issue 链接与正文；
- 按登记分支查询打开的 PR：`gh pr list --head <分支名> --state open --json number,url,isDraft`；无结果时中断并回到 `ci-runner`（`CI_NOT_READY`）。

开发信息与内容来源齐备后，进入第 2 步。

### 2. 确认 CI 已通过

- 执行 `gh pr checks <PR编号>`，确认全部检查通过、无失败、无待处理项；
- 存在失败或待处理项时中断，回到 `ci-runner`（`CI_NOT_READY`）。

CI 全部通过后，进入第 3 步。

### 3. 确认 PR 语言

用 `AskUserQuestion` 向人类确认 PR 标题与正文使用的语言，选项为「中文」「英文」，用户可通过「Other」指定其他语言；未确认语言前不得撰写或编辑 PR。

### 4. 补全标题与正文并转为可评审

PR 标题与正文一律取自 `docs/` 下对应序号的文件，并按已确认的语言撰写：

- **标题**：取自 `docs/dev-docs/<开发序号>/<title>-dev-doc.md` 文件名中的 `<title>`（英文 kebab-case 短名）；
- **背景**：取自 A 需求文档 `<title>-requirement.md` 或远端 Issue；
- **改动摘要**：取自开发文档中的数据结构与函数定义，并与实际 diff 对齐；
- **验证方式**：取自 `docs/dev-docs/<开发序号>/test-report/test-report.md` 中的实际执行命令与结果；
- **影响面**：取自开发文档声明的工作区与本次 diff 涉及的文件；
- **回滚方案**：依据本次 diff 与开发文档的改动范围给出。

用 `gh pr edit <PR编号> --title <标题> --body-file <临时文件>` 补全同名 PR 的标题与正文；临时文件放在仓库之外，编辑完成后删除。标题与正文写入后，用 `gh pr ready <PR编号>` 转为可评审。

### 5. 校验并结束

逐项检查以下内容：

- 远端 PR 为打开状态且已转为可评审（非 draft），标题与正文非空、语言与第 3 步确认一致；
- `gh pr checks <PR编号>` 显示全部检查通过，未使用 `--admin`，未合并 PR、未修改 `main`；
- PR 标题与正文内容均来自 `docs/` 与真实 diff，未引入 docs 之外的信息；
- 未写入本地 PR 副本，也未在 `docs/dev-docs/` 下新增文件；
- 临时 `--body-file` 已删除且位于仓库之外。

**校验脚本**：本 Skill 附带 `evals/verify_artifacts.py`（校验远端 PR 的标题、正文、可评审状态与 CI 结果）。此处仅**显式声明其存在**；**仅在本步骤**调用：

```bash
python evals/verify_artifacts.py <owner/repo> <PR编号>
```

脚本通过 `gh pr view` 与 `gh pr checks` 校验远端 PR，不读取本地副本。全部检查通过后输出产物并结束本阶段；任一项不通过时回到第 4 步修正后重新校验。

## 输入 / 输出

```text
pr_creator(
  开发序号: string,                       // 必填：取自 docs/dev-docs/<开发序号>/dev-context.md
  登记分支: string,                       // 必填：取自同一登记文件的「分支名」
  PR仓库: string,                         // 必填：PR 所在仓库，形如 owner/repo
  PR语言: "中文" | "英文" | null,         // 可选：PR 标题与正文语言；未确认时必须先用 AskUserQuestion 确认
  PR编号: number | null,                  // 可选：ci-runner 已创建的草稿 PR；缺省按登记分支查询
) -> SkillResult

SkillResult {
  status: "success" | "failed",
  artifacts: string[],                    // 远端 PR 地址
  pr: {
    编号: number,
    链接: string,
    语言: string
  } | null,
  errors: SkillError[]
}

SkillError {
  code: string,                           // 与「失败处理」的错误码一一对应
  message: string,
  recoverable: boolean
}
```

## 失败处理

| 失败场景 | 判定条件 | 处理动作 |
| --- | --- | --- |
| CI 草稿 PR 不存在 | 按登记分支查询不到打开的 PR | 中断；回到 `ci-runner` 创建或复用草稿 PR（`CI_NOT_READY`） |
| CI 未全部通过 | `gh pr checks <PR编号>` 存在失败或待处理项 | 中断，不转为可评审；回到 `ci-runner` 修复 CI（`CI_NOT_READY`） |
| 开发上下文登记文件缺失 | `docs/dev-docs/<开发序号>/dev-context.md` 不存在，或登记的分支名、开发序号、项目根目录不一致 | 中断；由用户显式调用 `$spec-manager` 补齐登记信息后重新执行本阶段（`CONTEXT_MISSING`） |
| 当前分支不是登记分支 | `git branch --show-current` 与登记「分支名」不一致，且切换失败 | 中断并保留原始报错；提示人类检查分支状态后重试，禁止自行创建分支（`BRANCH_MISMATCH`） |
| PR 内容来源缺失 | `docs/dev-docs/<开发序号>/` 下缺少 A 需求文档、开发文档或测试报告，且无法从 Issue 取得背景 | 中断；用 `AskUserQuestion` 向人类询问后再写，不得写成未确认内容（`DOCS_MISSING`） |
| PR 语言未确认 | 人类尚未确定 PR 标题与正文使用的语言 | 中断，不编辑 PR；用 `AskUserQuestion` 确认「中文」「英文」后再继续（`LANGUAGE_UNCONFIRMED`） |
| git 或 gh 不可用 | `git status` 或 `gh auth status` 报错 | 中断并保留原始报错；提示人类配置 git / gh 后重试（`GIT_UNAVAILABLE`） |
| gh 命令失败 | `gh pr list`、`gh pr edit`、`gh pr ready`、`gh pr checks` 等命令非零退出，或网络、权限报错 | 中断并保留原始报错；向人类报告，禁止伪造 CI 结果或跳过失败（`COMMAND_FAILED`） |
| 校验脚本无法执行 | Python 未安装、脚本路径错误或权限不足 | 中断并保留原始报错；提示人类安装 Python 或检查路径后重试，禁止以手工检查替代脚本（`SCRIPT_FAILED`） |
| 产物校验未通过 | 「5. 校验」中任一项不满足，或 `verify_artifacts.py` 以退出码 1 结束 | 本阶段不得收尾；回到第 4 步修正后重新校验（`VALIDATION_FAILED`） |

## 示例

### 示例 1：补全同一个草稿 PR 并转为可评审（成功）

输入：

```text
开发序号：001
登记分支：feat/12-order-cancel
PR仓库：owner/order-service
PR语言：中文
PR编号：45
```

关键步骤：读取 `docs/dev-docs/001/` 下的需求文档、开发文档与测试报告 → `gh pr list --head feat/12-order-cancel` 得到 PR #45 → `gh pr checks 45` 全部通过 → 确认语言为中文 → 标题取自 `order-cancel-dev-doc.md`，正文取自需求、开发文档与 `test-report/test-report.md` → `gh pr edit 45 --title ... --body-file <仓库外临时文件>` → 删除临时文件 → `gh pr ready 45` → `verify_artifacts.py owner/order-service 45` 退出码 0。

输出：

```text
status: success
artifacts: ["https://github.com/owner/order-service/pull/45"]
pr: { 编号: 45, 链接: "https://github.com/owner/order-service/pull/45", 语言: "中文" }
errors: []
```

### 示例 2：CI 尚未通过（失败）

输入：

```text
开发序号：002
登记分支：feat/13-refund-approval
PR仓库：owner/order-service
PR语言：null
PR编号：46
```

输出：

```text
status: failed
artifacts: []
pr: null
errors: [
  { code: "CI_NOT_READY", message: "PR #46 的 CI 检查未全部通过，已暂停", recoverable: true }
]
处理动作：中断；回到 ci-runner 修复 CI 后再进入本阶段
```
