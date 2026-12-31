---
name: conformance-reviewer
description: 代码符合性审查阶段（阶段 E2）：在代码变动后（不含注释）只读审查业务实现是否符合状态流转流程图、开发文档与公有接口契约；implementer 完成后必审，test-runner 与 ci-runner 仅在改动业务实现代码后触发；审查不通过时在对话中简述差异并用 AskUserQuestion 询问处理去向（implementer 修复 / 修改设计 / 暂不处理），通过时按触发来源给出下一阶段命令或交回调用方；只审查、不修改代码、不写文件。仅在用户显式调用本 Skill（如 `$conformance-reviewer`）或由 `/prompts:fitp-workflow` 调度时使用，不得因对话中出现相关关键词自动触发。
compatibility: python3.12+；依赖 git（读取登记分支相对 main 的代码差异），无需 gh。
metadata:
  author: XK_XK
  version: 1.0
---

# conformance-reviewer

在代码变动后只读审查业务实现是否与已批准的设计一致：对照状态流转流程图、开发文档与公有接口契约列出差异，不修改任何代码或文档，也不写本地产物。本 Skill 位于编码实现（E）之后、测试流程（F）之前，是 `implementer` 完成后的必经审查；`test-runner` 与 `ci-runner` 仅在改动业务实现代码后触发同一审查动作。

## 适用场景

- 适用：仅在用户显式调用本 Skill（如 `$conformance-reviewer`）或由 `/prompts:fitp-workflow` 调度时使用；适用于业务实现代码已发生改动，需要核对实现是否符合 `docs/dev-docs/<开发序号>/` 下 `<title>-flowchart.md`、`<title>-dev-doc.md` 与 `<title>-interface-contract.md` 的场景。典型触发：`implementer` 阶段完成后必审；`test-runner` 在实现缺陷（K）修复后、`ci-runner` 在其修复改动涉及业务实现代码时触发。
- 不适用：尚无业务实现代码改动；需要修改代码（由 `implementer` / `test-runner` 处理）或修改设计（由 `dev-doc-writer` 处理）；通用代码质量、安全与风格审查；测试执行、CI 与 PR 提交（由 `test-runner` / `ci-runner` / `pr-creator` 处理）。

## 必要前提

1. **开发信息已登记**：`docs/dev-docs/<开发序号>/dev-context.md` 存在，含开发序号、分支名、项目根目录与工作区表格（至少一条「读写」）；独立调用时从 `docs/dev-docs/*/dev-context.md` 定位开发序号（唯一候选直接使用，多个候选用 `AskUserQuestion` 确认，无候选时中断并提示改用 `/prompts:fitp-workflow`）。不满足时中断；由用户显式调用 `$spec-manager` 补齐登记信息后重新执行本阶段（`CONTEXT_MISSING`）。
2. **三份设计产物存在且同名**：`docs/dev-docs/<开发序号>/` 下同时存在 `<title>-flowchart.md`、`<title>-dev-doc.md`、`<title>-interface-contract.md`，三者 `<title>` 一致且内容非空。不满足时中断，回到 `dev-doc-writer` 补齐设计（`DESIGN_MISSING`）。
3. **当前分支为登记分支**：执行前在项目根目录内用 `git branch --show-current` 检查；不是时切换到登记「分支名」，切换失败中断（`BRANCH_MISMATCH`）。
4. **审查基线可取得**：`main` 或 `origin/main` 存在，且能计算其与 HEAD 的 merge-base。不满足时中断，用 `AskUserQuestion` 确认审查基线后再执行（`BASELINE_UNAVAILABLE`）。
5. **git 可用**：`git status` 能成功执行。不满足时中断并保留原始报错（`GIT_UNAVAILABLE`）。

## 执行约束

- 必须：只读审查——禁止修改任何代码、测试、配置、文档、开发规范与 `dev-context.md`；禁止 commit、push、创建分支；禁止新增或改写任何文件。
- 必须：审查基线为登记分支相对 `main` 的完整 diff；工作区存在未提交改动时先提示并取得用户确认后纳入本次审查；无法取得基线时中断。
- 必须：只审查业务实现代码——排除测试代码、CI / 流水线配置、依赖与构建配置、文档、Git 系文件；纯注释改动不计入差异（不含注释）。
- 必须：期望只取自三份设计产物；文档未定义的状态、实体、接口、字段或错误码不得作为审查期望，也不得臆测。
- 必须：按「流程图一致性 → 开发文档一致性 → 公有接口契约一致性 → 日志规范一致性」逐项比对，每条差异记录为差异条目（类别、文件与位置、代码事实、设计期望、是否实质性）。
- 必须：日志规范一致性按项目实际语言核对——Java 业务代码只写 SLF4J（不 import `ch.qos.logback`，异常作为最后一个参数传入）；Python 默认 `logging`、结构化用 `structlog` 且经 `structlog.stdlib` 桥接；Rust 默认 `log` + `env_logger`、异步 / 结构化用 `tracing`；C++ 默认 `spdlog` 且统一从项目封装的 logger 入口取 logger；关键任务（生命周期 / 初始化、业务状态、外部交互、异常处理）须有日志且错误日志含错误链与上下文、敏感信息已脱敏。
- 必须：实质性不一致（期望行为、状态流转、公有接口签名、入参 / 出参字段与类型、错误码、数据结构、幂等规则）即判不通过；命名风格、格式化、注释、代码组织等不影响契约的差异只记录、不阻断。
- 必须：审查不通过时先在对话中简述差异，再用 `AskUserQuestion` 给出三个选项：「修改现有代码对齐原设计（由 implementer 修复）」「修改设计文档对齐现有代码」「暂不处理，仅保留审查结论」，不得替用户拍板。
- 必须：命令输出按触发来源区分——触发来源为 `implementer` 或本 Skill 独立调用时，由本 Skill 输出命令：通过输出 `-stage=test-plan`，不通过按用户选择输出 `-reStage=implement` / `-reStage=dev-doc`，选择「暂不处理」时不输出命令；触发来源为 `test-runner` / `ci-runner` 时，本 Skill 不输出任何命令，只回传「结论 + 建议去向」，由调用方在结束其阶段时输出。
- 必须：允许执行编译与静态检查命令（Rust 用 `cargo check`、`cargo build`、`cargo clippy`、`cargo fmt`；Java 用 `mvn -q compile` / `gradle compileJava`；Python 用 `ruff check` / `mypy`；C++ 用 `cmake --build` / `clang-tidy`）；禁止执行 `cargo test`、`cargo run`、`mvn test`、`pytest`、`ctest` 或任何运行测试代码的命令，测试执行属于 `test-runner` 阶段。
- 必须：审查结论不落盘；需要输出回流命令时（含由调用方转出）统一使用提示语「如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段」。
- 禁止：修改代码或设计以迁就审查结论；发现设计本身有问题时只能建议回流 `dev-doc-writer`，不得自行改文档。
- 禁止：把审查差异与结论写成文件；差异与结论只出现在对话中。
- 只能写入：无（不新增、不修改任何文件或目录）。

## 工作流程

### 1. 读取登记信息与设计基线

- 读取 `docs/dev-docs/<开发序号>/dev-context.md`，取得开发序号、分支名、项目根目录与工作区清单（至少一条「读写」为审查重点）；
- 在项目根目录内按登记分支自检并切换；
- 读取 `docs/dev-docs/<开发序号>/` 下同 `<title>` 的 `<title>-flowchart.md`、`<title>-dev-doc.md`、`<title>-interface-contract.md`，提取期望集合：
  - 流程图：状态集合、每个状态的进入 / 退出条件、事件与触发方、允许与禁止的流转、终态、异常与超时分支；
  - 开发文档：实体与字段、函数签名、公开属性、多线程属性、错误码；
  - 公有接口契约：URL 与方法、入参 / 出参字段与类型、错误码及场景、状态枚举、幂等规则。
- 三份产物缺失、为空或 `<title>` 不一致时中断，回到 `dev-doc-writer` 补齐。

### 2. 取得并过滤代码变更

- 确定基线：`git rev-parse --verify main`，不存在时改用 `origin/main`；两者都不可用时中断并用 `AskUserQuestion` 询问审查基线；
- 用 `git merge-base <基线> HEAD` 取得分叉点，再用 `git diff <分叉点>..HEAD --stat` 与 `git diff <分叉点>..HEAD` 读取完整改动；
- `git status --porcelain` 非空时，说明存在未提交改动并用 `AskUserQuestion` 确认是否纳入本次审查；确认后把未提交改动一并纳入；
- 按以下规则过滤，只保留业务实现代码：
  - 排除测试代码（如 `tests/`、`__tests__/`、`*_test.rs`、`*.test.*`、`*.spec.*` 等项目约定的测试目录与文件）；
  - 排除 CI / 流水线配置（如 `.github/`、`ci/`、`.gitlab-ci.yml` 等）；
  - 排除依赖与构建配置（如 `pom.xml`、`build.gradle`、`pyproject.toml`、`requirements.txt`、`Cargo.toml`、`CMakeLists.txt`、`package.json` 等）；
  - 排除文档（`docs/`、`*.md`）与 Git 系文件（`.git/`、`.gitignore` 等）；
  - 排除只涉及注释 / 文档注释的 hunk。
- 过滤后没有业务实现代码改动时，结论记为「通过（无业务代码变动）」，直接进入第 4 步。

### 3. 逐项比对并判定

按三类逐项核对，所有差异记录为差异条目：

| 类别 | 检查项 |
| --- | --- |
| 流程图一致性 | 状态集合与命名；状态进入 / 退出条件；事件与触发方；允许 / 禁止的流转；终态；异常与超时分支 |
| 开发文档一致性 | 实体与字段；函数签名与返回 / 错误类型；公开属性；多线程属性；错误码 |
| 公有接口契约一致性 | URL 与方法；入参 / 出参字段、类型与必填；错误码与场景；状态枚举；幂等规则 |
| 日志规范一致性 | 日志库选型是否与项目实际语言一致；关键任务是否记录日志；错误日志是否含错误链与上下文；敏感信息是否脱敏 |

- 差异条目字段：编号、类别、文件与位置（文件路径 + 行号或函数名）、代码事实、设计期望、是否实质性；
- 存在任一条实质性差异 → 结论「不通过」；只有非实质性差异或无差异 → 结论「通过」。

### 4. 输出结论并按结论处理

- **不通过**：
  1. 在对话中用表格简述差异条目，只列实质性差异，非实质性差异汇总说明；
  2. 用 `AskUserQuestion` 询问处理去向，三个选项：
     - 「修改现有代码对齐原设计（由 implementer 修复）」→ 建议去向 `implement`；
     - 「修改设计文档对齐现有代码」→ 建议去向 `dev-doc`；
     - 「暂不处理，仅保留审查结论」→ 建议去向 `null`，不输出回流命令；
  3. 按触发来源处理：
     - 触发来源为 `implementer` 或独立调用 → 按建议去向输出 `/prompts:fitp-workflow -devId=<开发序号> -reStage=implement` 或 `-reStage=dev-doc`；
     - 触发来源为 `test-runner` / `ci-runner` → 不输出命令，把「结论：不通过 + 用户选择 + 建议去向」交回调用方，由调用方在结束阶段时输出；
  4. 需要输出回流命令时（含由调用方转出），必须使用提示语「如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段」。
- **通过**：
  - 触发来源为 `implementer` 或独立调用 → 输出 `/prompts:fitp-workflow -devId=<开发序号> -stage=test-plan`，并按统一提示语给出该命令；
  - 触发来源为 `test-runner` / `ci-runner` → 把「通过」与差异汇总交回调用方，由调用方继续本阶段，不输出跨阶段命令。
- **通过（无业务代码变动）**：按上一条相同规则输出结论与命令，或交回调用方，并在结论中注明无业务代码变动。

### 5. 校验

- `git status --porcelain` 与审查开始前一致，未产生任何文件改动；
- 未执行 commit、push 或分支创建 / 删除；
- 差异条目与结论已在对话中完整输出，且日志规范一致性已按项目实际语言核对并记录结论；
- 通过时已按触发来源给出正确的下一阶段命令或交回调用方；不通过时已按触发来源输出命令，或把结论与建议去向交回调用方。

## 输入 / 输出

```text
conformance_reviewer(
  开发序号: string,                    // 必填：取自 docs/dev-docs/<开发序号>/dev-context.md
  审查分支: string,                    // 必填：取自同一登记文件的「分支名」
  触发来源: "implementer" | "test-runner" | "ci-runner" | "standalone", // 必填：决定命令输出与通过后的去向
  审查基线: string | null,             // 可选：缺省 main，不存在时用 origin/main
  改动说明: string | null,             // 可选：调用方提供的本次代码改动说明，仅作辅助定位
) -> SkillResult

SkillResult {
  status: "success" | "failed",        // success 表示审查已完成，结论由「结论」字段区分
  结论: "通过" | "不通过",
  差异: DiffItem[],                    // 仅不通过时非空
  建议去向: "implement" | "dev-doc" | null, // 不通过时按用户选择给出；供调用方在结束阶段时输出命令
  后续命令: string | null,              // 仅触发来源为 implementer / standalone 且需要时给出：通过为 -stage=test-plan；不通过为 -reStage=implement / -reStage=dev-doc
  errors: SkillError[]
}

DiffItem {
  编号: string,
  类别: "流程图" | "开发文档" | "公有接口契约" | "日志规范",
  文件: string,
  位置: string,
  代码事实: string,
  设计期望: string,
  实质性: boolean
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
| 开发上下文登记文件缺失 | `docs/dev-docs/<开发序号>/dev-context.md` 不存在，或缺少开发序号 / 分支名 / 项目根目录 / 工作区，或工作区无「读写」项 | 中断；由用户显式调用 `$spec-manager` 补齐登记信息后重新执行本阶段（`CONTEXT_MISSING`） |
| 设计产物缺失 | 三份产物任一缺失、内容为空或 `<title>` 不一致 | 中断；回到 `dev-doc-writer` 补齐设计（`DESIGN_MISSING`） |
| 当前分支不是登记分支 | `git branch --show-current` 与登记「分支名」不一致，且切换失败 | 中断并保留原始报错；禁止自行创建分支（`BRANCH_MISMATCH`） |
| git 不可用 | `git status` 报错 | 中断并保留原始报错；提示用户配置 git 后重试（`GIT_UNAVAILABLE`） |
| 审查基线不可用 | `main` 与 `origin/main` 均不存在，或 merge-base 失败 | 中断；用 `AskUserQuestion` 确认审查基线后再执行（`BASELINE_UNAVAILABLE`） |
| 工作区存在未提交改动且未确认 | `git status --porcelain` 非空，用户未确认是否纳入本次审查 | 中断；用 `AskUserQuestion` 向用户确认后再继续（`WORKSPACE_DIRTY`） |
| 改动越界 | diff 中出现登记工作区之外的业务代码改动 | 中断并列出越界文件；由人类确认后，按「非阶段回流」由 `$spec-manager` 修正登记，或使用对应实现阶段命令重新执行（`OUT_OF_SCOPE_CHANGE`） |
| 设计无法形成期望 | 文档未定义待审查的状态、接口或字段，无法比对 | 中断；回到 `dev-doc-writer` 补齐设计（`DESIGN_INCOMPLETE`） |
| 审查不通过 | 存在实质性差异 | 正常完成审查：输出差异清单并用 `AskUserQuestion` 询问处理去向（`REVIEW_FAILED`） |
| 只读约束被破坏 | 审查过程中产生文件改动、commit 或分支操作 | 立即停止并报告，不得以审查名义修改任何文件（`READONLY_VIOLATION`） |
| 处理去向未确定 | `AskUserQuestion` 未取得明确选择 | 中断，不输出任何回流命令；待用户明确后再继续（`DECISION_PENDING`） |

## 示例

### 示例 1：implementer 完成后审查通过

输入：

```text
开发序号：12
审查分支：feat/12-order-status
触发来源：implementer
审查基线：main
```

关键步骤：读取 `docs/dev-docs/12/dev-context.md` 与三份设计产物 → 切换到 `feat/12-order-status` → 用 merge-base 取得 6 个文件改动 → 过滤掉 2 个测试文件与 1 处纯注释改动 → 比对状态集合、接口字段与错误码，无实质性差异 → 结论通过 → 输出 `-stage=test-plan`，并按统一提示语给出命令。

输出：

```text
status: success
结论: 通过
差异: []
建议去向: null,
后续命令: "/prompts:fitp-workflow -devId=12 -stage=test-plan"
errors: []
```

### 示例 2：审查不通过并询问处理去向

输入：

```text
开发序号：13
审查分支：feat/13-refund
触发来源：implementer
审查基线：main
```

关键步骤：diff 显示 `refund_service.rs` 只处理「审批通过」，未处理开发文档定义的「审批驳回后回到已支付」状态流转 → 记录实质性差异 1 条 → 对话简述差异 → `AskUserQuestion` 三选一，用户选择「由 implementer 修复」→ 输出回流命令 `-reStage=implement`，提示语为「如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段」。

输出：

```text
status: success
结论: 不通过
差异: [
  { 编号: "D-001", 类别: "流程图", 文件: "src/refund/refund_service.rs", 位置: "approve()",
    代码事实: "仅处理审批通过分支", 设计期望: "审批驳回后回到已支付状态", 实质性: true }
]
建议去向: "implement",
后续命令: "/prompts:fitp-workflow -devId=13 -reStage=implement"
errors: []
```

### 示例 3：无业务代码变动（通过）

输入：

```text
开发序号：12
审查分支：feat/12-order-status
触发来源：ci-runner
审查基线：main
```

关键步骤：diff 只有 `.github/workflows/ci.yml` 与 `Cargo.lock` → 过滤后无业务实现代码 → 结论「通过（无业务代码变动）」→ 交回 `ci-runner` 继续本阶段。

输出：

```text
status: success
结论: 通过
差异: []
建议去向: null,
后续命令: null
errors: []
```
