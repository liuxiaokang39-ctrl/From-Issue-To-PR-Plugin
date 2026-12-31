---
name: ci-runner
description: CI 测试阶段（阶段 L / M）：以已登记分支创建或复用同一个草稿 PR 触发 PR 流水线，监控 CI 并判断结果；通过后交由 pr-creator 完成 N 阶段，不通过时定位失败原因，仅修复 CI / 依赖 / 流水线配置（R2），业务实现缺陷、测试 / 用例缺陷或设计缺陷按 J 输出对应回流命令，不修改业务代码、不写本地 CI 报告。仅在用户显式调用本 Skill（如 `$ci-runner`）或由 `/prompts:fitp-workflow` 调度时使用，不得因对话中出现相关关键词自动触发。
compatibility: python3.12+；依赖 git 与 gh CLI（GitHub CLI），执行时 git 与 gh 须可用且 `gh auth status` 已登录认证，并具备创建 PR、查看 CI 检查的权限。
metadata:
  author: XK_XK
  version: 1.0
---

# ci-runner

在测试执行（G / H）之后，用已登记分支创建或复用同一个草稿 PR 触发 CI，监控并判断 L / M；通过后把同一个 PR 交给 `pr-creator`，不通过时只修复 CI 侧问题或按 J 回流。本 Skill 位于测试执行之后、N 之前，不改动业务代码、不合并 PR、不写本地 CI 报告；R2 修复若触及业务实现代码，须在重新等待 CI 前触发 `conformance-reviewer`（阶段 E2）审查。

## 适用场景

- 适用：仅在用户显式调用本 Skill（如 `$ci-runner`）或由 `/prompts:fitp-workflow` 调度时使用；适用于测试已通过、需要判断远端仓库类型、fork 时同步上游、以草稿 PR 触发 CI、监控结果并修复 CI 侧问题的场景。
- 不适用：测试未通过或测试流程需重新设计（回到 `test-runner` / `test-planner`）；PR 标题正文补全与转为可评审（由 `pr-creator` 处理）；合并 PR、修改业务实现或设计。

## 必要前提

1. **前置阶段已完成**：`docs/dev-docs/<开发序号>/test-report/test-report.md` 存在且记录全部场景通过，`docs/dev-docs/<开发序号>/` 下存在 A 需求文档 `<title>-requirement.md` 与开发文档；不满足时中断并回到对应上游阶段（`INPUT_INVALID`）。
2. **开发信息已登记**：分支名、项目根目录与开发序号取自 `docs/dev-docs/<开发序号>/dev-context.md`，独立调用时从 `docs/dev-docs/*/dev-context.md` 定位开发序号（唯一候选直接使用，多个候选用 `AskUserQuestion` 确认，无候选时中断并提示改用 `/prompts:fitp-workflow`）；登记文件缺失或不一致时中断；由用户显式调用 `$spec-manager` 补齐登记信息后重新执行本阶段（`CONTEXT_MISSING`）。
3. **当前分支为登记分支**：执行前用 `git branch --show-current` 检查当前分支是否为登记「分支名」；不是时切换到该分支，切换失败则中断并报告（`BRANCH_MISMATCH`）。
4. **工作区干净**：`git status` 显示无未提交改动；存在时中断，用 `AskUserQuestion` 向用户确认处理方式，不强行切换或丢弃改动（`WORKSPACE_DIRTY`）。
5. **git 与 gh 可用**：`git status` 与 `gh auth status` 均能成功执行；不满足时中断并保留原始报错（`GIT_UNAVAILABLE`）。
6. **远端仓库类型可判断**：`git remote -v` 与 `gh repo view --json isFork,parent` 能确认当前远端是主仓库还是 fork 仓库；无法判断时中断，用 `AskUserQuestion` 向用户确认，不自行执行同步（`REPO_UNKNOWN`）。

## 执行约束

- 必须：只使用 `dev-context.md` 登记的同一个分支；禁止创建 / 重命名 / 删除开发分支。
- 必须：PR 先以草稿形式创建（或复用同一个草稿 PR）以触发 CI，所有 CI 检查实际通过后，才可把 PR 交给 `pr-creator`。
- 必须：奥卡姆剃刀——只修改 CI 报错明确指出的 CI / 依赖 / 流水线配置，不做报错之外的改动、重构或「顺手改进」。
- 必须：R2 只允许修改 CI 配置、流水线脚本与依赖配置文件；禁止修改业务代码、测试代码、开发文档与设计。
- 必须：R2 修复后若出现业务实现代码改动（正常 R2 不应发生），在重新等待 CI 前调用 `conformance-reviewer`（触发来源 `ci-runner`）审查；审查不通过时，由本 Skill 接收其「结论 + 建议去向」，按用户选择输出 `-reStage=implement` 或 `-reStage=dev-doc`（提示语「如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段」），不得绕过审查继续 CI。
- 必须：若 CI 失败由业务实现缺陷、测试 / 用例缺陷或设计缺陷导致，本 Skill 不修改任何代码，只输出失败分类、回流目标与对应回流命令，交由 `test-runner` / `test-planner` / `dev-doc-writer` 处理。
- 必须：判断 R2 与本地复现构建 / 静态检查问题时，按项目实际语言使用对应命令（见第 5 步的命令清单），不混用其他语言的工具链。
- 必须：不写本地 CI 报告或测试报告；CI 结果只从 `gh pr checks` / `gh run view` 的实际输出取得，禁止虚构或复用旧结果。
- 必须：fork 仓库先同步上游 `main` 再触发 CI；同步失败或产生冲突时暂停并报告，不擅自解决。
- 必须：凡需要向用户提问或确认的环节（仓库类型、未提交改动处理、合并冲突、失败处理去向），一律使用 `AskUserQuestion`（或同类选项式接口）给出可选方案，禁止只以纯文本开放式提问；用户可通过「Other」补充选项之外的内容。唯一例外为流程启动时由入口输出的「请描述本次开发计划的需求」。
- 禁止：合并 PR、使用 `gh pr merge --admin`、跳过 / 禁用 / 忽略 CI 检查，或修改 PR 为可评审（`gh pr ready` 由 `pr-creator` 执行）。
- 禁止：创建 PR 之外的远端产物，或在本仓库内新增 CI 报告、PR 副本等本地文件。
- 只能修改：CI 配置、流水线脚本与依赖配置文件（R2 范围）；不修改业务代码、测试代码、开发规范与开发上下文登记文件。

**参考文件**：本 Skill 附带下列文件，此处仅**显式声明其存在**，不展开其正文：

- `references/GitHub-CLI.md`（gh 命令参考，含 `gh pr create`、`gh pr list`、`gh pr checks`、`gh run view`）：**仅在创建 / 复用 PR、查看 CI 结果时**读取；
- `references/GitHub-submit.md`（Conventional Commits 规范与 Git 安全约束）：**仅在执行 git 提交或推送时**读取；
- `evals/verify_artifacts.py`（校验开发上下文与远端 CI 状态）：**仅在第 6 步校验时**调用。

## 工作流程

### 1. 读取开发信息与前置产物

- 从 `docs/dev-docs/<开发序号>/dev-context.md` 读取开发序号、分支名与项目根目录；
- 确认 `test-report/test-report.md` 记录全部场景通过，并读取 A 需求文档与开发文档，作为失败分类与回流判断的依据；
- 在项目根目录内按登记分支自检并切换；工作区不干净时先向用户确认处理方式。

输入齐备后，进入第 2 步。

### 2. 判断远端仓库类型，fork 时同步上游 main

用 `git remote -v`、`gh repo view --json isFork,parent` 判断当前远端是主仓库还是 fork 仓库：

- **fork 仓库** → 上游 remote 不存在时添加 `git remote add upstream <上游仓库地址>`；`git fetch upstream`；同步 `main`（`git checkout main` + `git merge upstream/main`，或 `gh repo sync`）并 `git push origin main`；完成后切回登记分支；
- **主仓库** → 跳过本步；
- **无法判断** → 先用 `AskUserQuestion` 询问用户，不自行执行同步。

同步或推送失败、产生冲突时暂停并报告，不擅自解决。远端类型已确定且 fork 场景已同步后，进入第 3 步。

### 3. 创建或复用同一个草稿 PR 触发 CI

- 先查询登记分支是否已有打开的 PR：`gh pr list --head <分支名> --state open --json number,url,isDraft`；
- 已有 PR → 复用，不重复创建；
- 没有 PR → 用 `gh pr create --draft` 创建草稿 PR：head 为登记分支，base 为 `main`（fork 场景为上游主仓库的 `main`）；
- 记录 PR 编号与 URL；创建失败时中断并保留原始报错（`PR_CREATE_FAILED`）。

草稿 PR 已存在且 CI 已触发后，进入第 4 步。

### 4. 监控 CI 并判断 M

- 等待并查看 CI 结果：`gh pr checks <PR编号> --watch`；
- 失败时获取实际报错：`gh run view <run-id> --log-failed`，以报错原文为准，不猜测原因；
- 全部检查通过 → M 通过，进入第 6 步，并把 PR 交给 `pr-creator`（N）；
- 存在失败检查 → M 不通过，进入第 5 步。

### 5. CI 阶段 J：定位失败原因并决定回流

按报错原文判断失败类型：

| 失败类型 | 判定依据 | 处理动作 |
| --- | --- | --- |
| CI / 流水线问题（R2） | 构建、依赖、配置或流水线脚本问题，业务代码无需改动 | 本 Skill 修复 CI / 依赖 / 流水线配置，提交并推送后回到第 4 步重新等待 CI（`R2`） |
| 业务实现缺陷（K） | 失败指向业务逻辑、边界条件、参数校验或状态判断疏漏 | 不修改代码；输出失败分类与回流目标 `test-runner`，本阶段结束输出 `-reStage=test-run`（`K`） |
| 测试 / 用例缺陷（F） | 失败指向测试流程或断言不合理 | 不修改代码；输出回流目标 `test-planner`，本阶段结束输出 `-reStage=test-plan`（`F`） |
| 设计缺陷（C） | 按已批准的状态流转图实现仍无法完成需求 | 不修改代码；输出回流目标 `dev-doc-writer`，本阶段结束输出 `-reStage=dev-doc`（`C`） |

K / F / C 三种情形由本 Skill 按「失败回流」模板输出对应 `-reStage` 命令；R2 就地修复不输出回流命令。

按项目实际语言执行构建与静态检查，用于复现 R2 报错并验证修复（不执行测试命令）：

| 语言 | 构建 | 静态检查 |
| --- | --- | --- |
| Rust | `cargo build` / `cargo check` | `cargo clippy` / `cargo fmt --check` |
| Java | `mvn -q compile` / `gradle compileJava` | 项目已配置的 `checkstyle` / `spotbugs` 任务 |
| Python | 项目声明的构建 / 安装步骤（如 `pip install -e .`） | `ruff check` / `mypy` |
| C++ | `cmake -B build` + `cmake --build build` | `clang-tidy` |

R2 修复时遵守「只修改 CI 配置、流水线脚本与依赖配置文件」；修复必然触及业务代码时，立即停止并改按业务实现缺陷回流，不得修改业务代码。

R2 修复后重新等待 CI；修复后若存在业务实现代码改动，先调用 `conformance-reviewer` 审查，取得通过结论后再回到第 4 步；审查不通过时由本 Skill 按用户选择输出 `-reStage=implement` / `-reStage=dev-doc`（提示语「如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段」），选择「暂不处理」时不输出命令。全部通过后进入第 6 步。业务实现缺陷、测试 / 用例缺陷与设计缺陷三种情形直接结束本阶段并汇报回流目标与命令，不进入第 6 步。

### 6. 校验并结束

逐项检查以下内容：

- 草稿 PR 存在，且 head 为登记分支、base 为 `main`（fork 为上游主仓库 `main`）；
- `gh pr checks <PR编号>` 显示全部检查已通过，无失败、无待处理项；
- 本阶段未修改业务代码、测试代码、开发文档或设计，改动仅限 CI / 依赖 / 流水线配置（如有）；
- 未执行 `gh pr ready`、未合并 PR、未新增本地 CI 报告或 PR 副本；
- 未在 `main` 分支上直接提交业务改动。

**校验脚本**：本 Skill 附带 `evals/verify_artifacts.py`（校验开发上下文与远端 CI 状态）。此处仅**显式声明其存在**；**仅在本步骤**调用：

```bash
python evals/verify_artifacts.py docs/dev-docs/<开发序号> <PR编号>
```

脚本校验开发上下文存在、分支名非空，并在给定 PR 编号时校验 `gh pr checks` 全部通过。全部检查通过后输出产物并结束本阶段；任一项不通过时回到对应步骤修正后重新校验。

## 输入 / 输出

```text
ci_runner(
  开发序号: string,                    // 必填：取自 docs/dev-docs/<开发序号>/dev-context.md
  登记分支: string,                    // 必填：取自同一登记文件的「分支名」
  PR编号: number | null,               // 可选：已有草稿 PR 编号；缺省按登记分支查询或新建
  远端仓库类型: "main" | "fork" | null, // 可选：由第 2 步判断；无法判断时向用户确认
) -> SkillResult

SkillResult {
  status: "success" | "failed",
  artifacts: string[],                 // 远端 PR 地址
  ci: {
    PR编号: number,
    PR链接: string,
    结论: "通过" | "失败"
  } | null,
  reflow: "test-runner" | "test-planner" | "dev-doc-writer" | null, // M 不通过且非 R2 时的回流目标；本阶段结束据此输出 -reStage 命令
  errors: SkillError[]
}

SkillError {
  code: string,                        // 与「失败处理」的错误码一一对应
  message: string,
  recoverable: boolean
}
```

## 失败处理

| 失败场景 | 判定条件 | 处理动作 |
| --- | --- | --- |
| 前置产物缺失 | `test-report.md` 未记录全部通过，或 A 需求文档 / 开发文档缺失 | 中断；回到对应上游阶段补齐（`INPUT_INVALID`） |
| 开发上下文登记文件缺失 | `docs/dev-docs/<开发序号>/dev-context.md` 不存在，或登记的分支名、开发序号、项目根目录不一致 | 中断；由用户显式调用 `$spec-manager` 补齐登记信息后重新执行本阶段（`CONTEXT_MISSING`） |
| 当前分支不是登记分支 | `git branch --show-current` 与登记「分支名」不一致，且切换失败 | 中断并保留原始报错；提示用户检查分支状态后重试，禁止自行创建分支（`BRANCH_MISMATCH`） |
| 工作区不干净 | `git status` 显示存在未提交改动 | 中断；用 `AskUserQuestion` 向用户确认处理方式，禁止强行切换分支或丢弃改动（`WORKSPACE_DIRTY`） |
| git 或 gh 不可用 | `git status` 或 `gh auth status` 报错 | 中断并保留原始报错；提示用户配置 git / gh 后重试（`GIT_UNAVAILABLE`） |
| 远端仓库类型无法判断 | `git remote -v` 与 `gh repo view --json isFork,parent` 无法判定主仓库或 fork | 中断；用 `AskUserQuestion` 向用户确认仓库类型后再继续，不自行执行同步（`REPO_UNKNOWN`） |
| 上游同步或推送失败 | `git fetch upstream`、合并 `upstream/main` 或 `git push origin main` 非零退出或产生冲突 | 暂停并保留原始报错；向用户报告，不擅自解决（`SYNC_FAILED`） |
| 草稿 PR 创建失败 | `gh pr create --draft` 非零退出，或未返回 PR URL | 中断并保留原始报错；向用户报告，不伪造 PR（`PR_CREATE_FAILED`） |
| CI 检查失败且属于 R2 | 报错指向构建、依赖、配置或流水线脚本 | 仅修复 CI / 依赖 / 流水线配置后推送，回到第 4 步重新等待 CI（`CI_R2_FAILED`） |
| R2 修复需要改业务代码 | 报错只能通过修改业务代码解决 | 停止修改；若已产生业务代码改动，先调用 `conformance-reviewer` 审查；审查不通过时由本 Skill 按用户选择输出 `-reStage=implement` / `-reStage=dev-doc`，否则按业务实现缺陷输出 `-reStage=test-run`，不得修改业务代码（`R2_OUT_OF_SCOPE`） |
| CI 检查失败且属于业务 / 测试 / 设计缺陷 | 报错指向业务逻辑、测试流程或设计 | 不修改代码；输出失败分类、回流目标与对应 `-reStage` 命令，结束本阶段（`CI_REFLOW`） |
| `gh` 命令失败 | `gh pr list`、`gh pr checks`、`gh run view` 等命令非零退出，或网络、权限报错 | 中断并保留原始报错；向用户报告，禁止伪造 CI 结果（`COMMAND_FAILED`） |
| 校验脚本无法执行 | Python 未安装、脚本路径错误或权限不足 | 中断并保留原始报错；提示用户安装 Python 或检查路径后重试，禁止以手工检查替代脚本（`SCRIPT_FAILED`） |
| 产物校验未通过 | 「6. 校验」中任一项不满足，或 `verify_artifacts.py` 以退出码 1 结束 | 本阶段不得收尾；回到对应步骤修正后重新校验（`VALIDATION_FAILED`） |

## 示例

### 示例 1：CI 全部通过并交给 pr-creator（成功）

输入：

```text
开发序号：001
登记分支：feat/12-order-cancel
PR编号：null
远端仓库类型：fork
```

关键步骤：读取登记信息并切换到 `feat/12-order-cancel` → 判定为 fork，添加 upstream、同步 `main` 并推送 → `gh pr list --head feat/12-order-cancel` 无结果 → `gh pr create --draft` 创建 PR #45 → `gh pr checks 45 --watch` 全部通过 → `verify_artifacts.py docs/dev-docs/001 45` 退出码 0 → 汇报交给 `pr-creator`。

输出：

```text
status: success
artifacts: ["https://github.com/<owner>/<repo>/pull/45"]
ci: { PR编号: 45, PR链接: "https://github.com/<owner>/<repo>/pull/45", 结论: "通过" }
reflow: null
errors: []
```

### 示例 2：CI 失败且属于 R2（成功修复）

输入：

```text
开发序号：001
登记分支：feat/12-order-cancel
PR编号：45
远端仓库类型：main
```

关键步骤：`gh pr checks 45` 报告 `cargo fmt --check` 失败 → 判定为 CI 配置问题 → 修改 `.github/workflows/ci.yml` 中的格式检查配置并推送 → 重新 `gh pr checks 45 --watch` 全部通过 → 校验通过。全程未改业务代码。

输出：

```text
status: success
artifacts: ["https://github.com/<owner>/<repo>/pull/45"]
ci: { PR编号: 45, PR链接: "https://github.com/<owner>/<repo>/pull/45", 结论: "通过" }
reflow: null
errors: []
```

### 示例 3：CI 失败且属于业务实现缺陷（失败，回流）

输入：

```text
开发序号：002
登记分支：feat/13-refund-approval
PR编号：46
远端仓库类型：main
```

关键步骤：`gh pr checks 46` 的集成测试失败，报错指向退款状态判断漏分支 → 判定为业务实现缺陷 → 未修改任何代码 → 输出回流目标 `test-runner`，并按失败回流模板输出 `-reStage=test-run`。

输出：

```text
status: failed
artifacts: ["https://github.com/<owner>/<repo>/pull/46"]
ci: { PR编号: 46, PR链接: "https://github.com/<owner>/<repo>/pull/46", 结论: "失败" }
reflow: "test-runner"
errors: [
  { code: "CI_REFLOW", message: "CI 失败指向业务实现缺陷，需回流 test-runner", recoverable: true }
]
```
