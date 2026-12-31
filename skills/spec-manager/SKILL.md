---
name: spec-manager
description: 开发流程的管理角色（不占阶段序号）：启动检查时生成 / 更新单份语言无关的编码规范（各语言都遵守的最大公约数）与项目目录架构规范，规范变更写入迁移信息；流程启动时预分配（reserve）确认开发序号并创建 docs/dev-docs/<开发序号>/ 目录骨架；requirement-confirmer 确认 A 需求文档后调用一次开发信息分配（allocate），一次性分配开发分支与本次开发项目目录工作区（名称 / 类型（只读 | 读写）/ 目录，至少一条读写）并写入统一开发上下文登记文件。仅在用户显式调用本 Skill（如 `$spec-manager`）、由 `/prompts:fitp-workflow` 调度或由 requirement-confirmer 调用时使用，不得因对话中出现相关关键词自动触发。
compatibility: python3.9+；依赖 git（branch 是必需能力）。
metadata:
  author: XK_XK
  version: 5.0
---

# spec-manager

开发流程的管理角色，不是阶段链路中的一站：负责独占维护项目的编码规范（单份、语言无关的通用约束）与项目目录架构规范，并独占分配每次开发的序号、分支与项目目录工作区清单（只读 / 读写）。所有分配结果写入统一登记文件，其他 Skill 只读规范、只按登记值执行。

## 适用场景

- 适用：仅在用户显式调用本 Skill（如 `$spec-manager`）、由 `/prompts:fitp-workflow` 在流程启动时调用（启动检查 / 预分配开发序号），或由 `requirement-confirmer` 在 A 需求文档确认后调用一次（开发信息分配）时使用；适用于检查项目现状并生成 / 更新 `docs/dev-standards/` 下的两份规范，预分配开发序号并创建目录骨架，以及分配开发分支与工作区、创建目录骨架（如尚未创建）并写入登记文件。不因对话中出现相关关键词自动触发。
- 不适用：需求收敛与 Issue 创建（由 `requirement-confirmer`、`issue-writer` 处理）；状态流转流程图、公有接口契约与开发文档（由 `dev-doc-writer` 处理）；具体语言的专属约束（如 Rust 所有权与借用、C++ 内存模型，由各语言工具链与 `implementer` 的参考文件处理）；规范的可执行校验（linter / formatter 配置、CI 规则）。

## 必要前提

1. **执行模式可判定**：本次调用是「启动检查（bootstrap）」「预分配开发序号（reserve）」还是「开发信息分配（allocate）」。无法判定时必须用 `AskUserQuestion` 询问用户（选项为「启动检查」「预分配开发序号」「开发信息分配」），不得自行猜测。
2. **项目是可用的 git 仓库**：`git rev-parse --show-toplevel` 能返回仓库根目录；不能返回时中断，提示用户先初始化或修正 git 仓库。
3. **开发信息分配模式已有已确认的 A 需求文档**：存在 `docs/dev-docs/<开发序号>/<title>-requirement.md`，且能确认本次开发的 A 需求文档标题；Issue 为可选，Q=是时另有 `requirement-confirmer` 返回的远端 Issue 链接。不满足时中断；由用户显式调用 `$requirement-confirmer` 补齐并确认 A 需求文档后，重新执行本阶段（`REQUIREMENT_MISSING`）。
4. **项目目录可扫描**：`git rev-parse --show-toplevel` 返回仓库根目录后，可列出项目根目录内的目录结构，用于提出工作区候选清单。不满足时中断并保留原始报错（`REPO_INVALID`）。
5. **开发信息分配模式下两份规范已存在**：`docs/dev-standards/coding-standards.md` 与 `docs/dev-standards/project-architecture-standards.md` 均已由流程启动时的启动检查生成；缺失时中断，先执行启动检查（`SPEC_MISSING`）。

## 执行约束

- 必须：作为开发规范、开发序号目录骨架、开发上下文登记文件与开发分支的创建与登记者；分支只登记名称，不锁定、不独占。禁止其他 Skill 创建 / 重命名 / 删除分支，只允许切换到登记分支。
- 必须：规范文档只保留最新约束；发生变更时把「原约束 + 新约束 + 变更原因」写入 `docs/dev-standards/migration-info/<开发序号>-<规范短名>.md`（规范短名为 `coding-standards` 或 `project-architecture-standards`）。启动检查模式尚未分配开发序号时，迁移信息文件名中的 `<开发序号>` 取 `000`，表示非某次开发引入的规范维护。
- 必须：规范文档中的每条约束都要标注来源——现状归纳或实践补齐；来源标注规则见 `references/coding-standards-checklist.md`。
- 必须：编码规范固定为单份 `docs/dev-standards/coding-standards.md`，只写各语言都适用的通用约束（最大公约数）；具体语言的专属约束不写入该文件，交由各语言工具链与 `implementer` 的语言参考文件处理。
- 必须：预分配开发序号模式一次性产出用户确认的开发序号，并创建 `docs/dev-docs/<开发序号>/` 及其 `task-list/`、`test-process/`、`task-report/`、`test-report/` 四个子目录；该模式不创建分支、不写 `dev-context.md`、不要求 A 需求文档已存在。
- 必须：开发信息分配模式一次性产出开发序号、分支名、项目根目录与工作区清单（名称、类型、目录）四项，并写入 `docs/dev-docs/<开发序号>/dev-context.md`；四项缺一不可，工作区清单至少一条为「读写」。
- 必须：开发信息分配模式沿用流程启动时已确认的开发序号与已创建的目录骨架；需求文档已由 `requirement-confirmer` 直接写入 `docs/dev-docs/<开发序号>/<title>-requirement.md`，本 Skill 不再迁移或改写需求文档。
- 必须：严格遵守「规范文档 → 开发序号与目录骨架（reserve）→ 需求文档写入 → 开发分支 / 工作区 / 登记文件（allocate）」的顺序，上一环节未完成禁止进入下一环节。
- 必须：一次开发只使用一个开发分支；多个工作区都位于项目根目录内，不额外创建分支，也不创建与仓库同级的独立工作目录，不引入 worktree。
- 必须：凡需要用户确认或选择的环节（执行模式、预分配序号、分支名、目录架构方案、工作区候选清单、工作区名称 / 类型 / 目录、分支冲突处理、失败处理去向），一律使用 `AskUserQuestion`（或同类选项式接口）给出可选方案，禁止只以纯文本开放式提问；用户可通过「Other」补充选项之外的内容。分支名按「有 Issue：`feat/<Issue编号>-<简述>`；无 Issue：`feat/<开发序号>-<简述>`」规则归纳后确认。唯一例外为流程启动时由入口输出的「请描述本次开发计划的需求」。
- 禁止：修改其他 Skill 的文件；禁止修改业务代码或既有构建配置（如 `pom.xml`、`build.gradle`、`pyproject.toml`、`Cargo.toml`、`CMakeLists.txt`）。
- 禁止：在既无 Issue 编号、又无开发序号时自行编造分支名；无 Issue 时使用 `feat/<开发序号>-<简述>`，有 Issue 时使用 `feat/<Issue编号>-<简述>`，不得混用。
- 禁止：规范文档中并存历史版本内容；历史变更只出现在 `docs/dev-standards/migration-info/` 下。
- 禁止：由其他 Skill 代为写入开发上下文登记文件，或把登记值改为未经本 Skill 确认的值。
- 只能修改：`docs/dev-standards/`（两份规范文档 + `migration-info/`）、`docs/dev-docs/<开发序号>/` 目录骨架与 `dev-context.md`、开发分支、项目根内为本次开发工作区新建的空目录。

**参考文件**：本 Skill 附带以下参考材料，此处仅**显式声明其存在**，不展开其正文：

- `references/coding-standards-checklist.md`（编码规范五类章节的检查项与来源标注口径）：**仅在第 2 步生成或更新编码规范时**读取；
- `references/project-architecture-scan.md`（目录扫描范围、职责描述口径与无目录架构时的推荐方案）：**仅在第 3、8 步扫描或描述项目目录架构时**读取；
- `assets/coding-standards-template.md`（编码规范文档模板）：**仅在第 2 步写入编码规范时**读取；
- `assets/project-architecture-template.md`（目录架构规范文档模板）：**仅在第 3 步写入目录架构规范时**读取；
- `assets/migration-info-template.md`（迁移信息模板）：**仅在第 2、3、8 步写入迁移信息时**读取；
- `assets/dev-context-template.md`（开发上下文登记文件模板）：**仅在第 8 步写入登记文件时**读取；
- `evals/verify_artifacts.py`（产物校验脚本）：**仅在第 9 步**调用。

## 工作流程

### 1. 判定执行模式并完成前置校验

- 判定本次调用为「启动检查」「预分配开发序号」还是「开发信息分配」；无法判定时用 `AskUserQuestion` 询问用户。
- 确认项目根：`git rev-parse --show-toplevel` 返回仓库根目录，否则中断（`REPO_INVALID`）。
- 记录已有产物：`docs/dev-standards/coding-standards.md`、`docs/dev-standards/project-architecture-standards.md` 是否存在，以及是否残留旧版 `docs/dev-standards/coding-standards.md`；`docs/dev-docs/` 下已有开发序号目录；创建 `docs/dev-standards/migration-info/`（不存在时）。
- 开发信息分配模式下确认 A 需求文档：`docs/dev-docs/<开发序号>/<title>-requirement.md`；不存在时中断；由用户显式调用 `$requirement-confirmer` 补齐并确认 A 需求文档后，重新执行本阶段（`REQUIREMENT_MISSING`）。

进入下一步的判定条件：执行模式已判定；启动检查模式进入第 2 步，预分配开发序号模式进入第 5 步，开发信息分配模式跳过第 2～5 步、直接进入第 6 步。

### 2. 启动检查模式：扫描并生成 / 更新编码规范

本步仅在启动检查模式下执行；预分配开发序号模式与开发信息分配模式不修改编码规范。

- 扫描代码现状，归纳项目实际采用的通用约定，覆盖五类章节：命名、错误处理、日志、文档注释、模块组织与可见性；语言专属约定（如 Rust 所有权与借用、C++ 内存模型）不写入本规范。
- 日志章节固定写入四语言选型：Java 业务代码只写 SLF4J、Logback 作实现；Python 默认 `logging`、结构化用 `structlog` 并桥接 stdlib；Rust 默认 `log` + `env_logger`、异步 / 结构化用 `tracing`；C++ 默认 `spdlog` 并统一从项目封装的 logger 入口取 logger。
- 缺失或明显不规范的地方，用各语言通用最佳实践补齐，并标注为「实践补齐」；来自代码现状的条目标注为「现状归纳」。
- 已有规范文档时，只更新与现状不一致的条目，并记录「变更项：原约束 → 新约束 → 变更原因」。
- 写入 `docs/dev-standards/coding-standards.md`，文档内只保留最新约束；存在变更项时按 `assets/migration-info-template.md` 写入 `docs/dev-standards/migration-info/000-coding-standards.md`。
- 存在旧版 `docs/dev-standards/rust-coding-standards.md` 时，以新建的 `coding-standards.md` 为准并删除旧文件；该改名与语言无关化不单写迁移信息。
- **参考文件**：`references/coding-standards-checklist.md` 与 `assets/coding-standards-template.md` 在本步读取。

进入下一步的判定条件：编码规范文档存在且内容非空。

### 3. 启动检查模式：扫描并生成 / 更新项目目录架构规范

本步仅在启动检查模式下执行；预分配开发序号模式与开发信息分配模式不修改目录架构规范。

- 已有目录结构时，按模板同时给出目录树与目录职责表（逐个目录描述职责），写入 `docs/dev-standards/project-architecture-standards.md`；扫描范围与描述口径按参考文件执行。
- 项目尚无目录架构规划时，用 `AskUserQuestion` 给出推荐方案供用户选择（选项至少包含「采用推荐方案」「在现有目录上补充说明」「由我描述（Other）」），按用户选择写入。
- 已有规范文档时，只更新发生变化的目录职责，并记录变更项；存在变更项时按迁移信息规则写入 `docs/dev-standards/migration-info/000-project-architecture-standards.md`。
- **参考文件**：`references/project-architecture-scan.md` 与 `assets/project-architecture-template.md` 在本步读取。

进入下一步的判定条件：目录架构规范文档存在且每个目录都有职责描述，目录架构方案已由用户确认。

### 4. 启动检查模式收尾：校验并结束

- 启动检查模式不分配开发序号、不创建开发分支、不写登记文件。
- 执行第 9 步的校验（不传开发序号），通过后结束。
- 本步仅在启动检查模式下执行；预分配开发序号模式进入第 5 步，开发信息分配模式进入第 6 步。

### 5. 预分配开发序号模式：确认序号并创建目录骨架

本步仅在预分配开发序号模式下执行。

- 开发序号已由流程入口用 `AskUserQuestion` 确认并传入时，直接沿用，不再重复提问。
- 未传入开发序号时，扫描 `docs/dev-docs/` 取最大序号 +1 作为候选序号，并用 `AskUserQuestion` 请用户确认，其他值由用户通过「Other」自行填写；`<开发序号>` 必须为正整数。
- `docs/dev-docs/<开发序号>/` 已存在时中断并用 `AskUserQuestion` 询问用户（选项为「沿用已有目录」「换序号新建」「取消本次执行」），禁止直接覆盖（`WORKSPACE_EXISTS`）。
- 创建 `docs/dev-docs/<开发序号>/`，并预建 `task-list/`、`test-process/`、`task-report/`、`test-report/` 四个子目录；本模式不创建分支、不写 `dev-context.md`、不要求 A 需求文档已存在。
- 人工复核：开发序号目录与四个子目录均已创建。

进入收尾的判定条件：开发序号已由用户确认，目录骨架已创建；完成后结束本模式，提示用户继续描述需求或进入后续阶段。

### 6. 分配开发信息：确认开发序号与分支名

本步仅在开发信息分配模式下执行。

- 开发序号优先沿用流程启动时预分配模式下已确认的数值；未预分配时扫描 `docs/dev-docs/` 取最大序号 +1 作为候选，并用 `AskUserQuestion` 请用户确认，其他值由用户通过「Other」自行填写。
- 归纳分支名：有 Issue 时按 `feat/<Issue编号>-<简述>`，无 Issue 时按 `feat/<开发序号>-<简述>`；用 `AskUserQuestion` 确认（给出归纳结果，其他值由用户通过「Other」填写）。
- 检查 `git branch` 是否已存在同名分支，冲突时中断并用 `AskUserQuestion` 询问用户（选项为「复用已有分支」「换序号新建」「取消本次执行」），禁止直接覆盖（`WORKSPACE_EXISTS`）。

进入下一步的判定条件：开发序号与分支名已由用户确认，分支名未被占用。

### 7. 确认开发序号目录骨架

- `docs/dev-docs/<开发序号>/` 与 `task-list/`、`test-process/`、`task-report/`、`test-report/` 四个子目录应已由预分配模式创建；缺失时在本步补齐创建。
- 复核 A 需求文档 `docs/dev-docs/<开发序号>/<title>-requirement.md` 存在且内容非空；缺失时中断（`REQUIREMENT_MISSING`）。

进入下一步的判定条件：开发序号目录与四个子目录均已存在，A 需求文档已位于序号目录。

### 8. 创建开发分支，确定并登记本次开发工作区

- 以当前仓库 HEAD 为基准创建分支（有 Issue 时为 `feat/<Issue编号>-<简述>`，无 Issue 时为 `feat/<开发序号>-<简述>`；`git branch <分支名>`）；创建后复核 `git branch` 中存在对应条目。本次开发只使用这一个分支，多个工作区都位于项目根目录内。
- 扫描项目根目录内的仓库目录，结合 A 需求文档与 `docs/dev-standards/project-architecture-standards.md` 的职责表，提出本次开发涉及的工作区候选清单，每条包含名称、类型（只读 / 读写）与目录（项目根相对路径）；一次开发涉及分层实现或跨多个相关目录时，按实际改动需要列出多条候选。
- 用 `AskUserQuestion` 先整体确认工作区候选清单，选项为「确认清单」「调整清单」「取消本次执行」；选择「调整清单」时按用户意见调整后再次整体确认。
- 候选清单整体确认后，用 `AskUserQuestion` 逐项确认每个工作区的名称、类型与目录：
  - 名称：给出候选名称，其他值由用户通过「Other」填写；名称在同一份登记文件内唯一；
  - 类型：选项为「读写」「只读」；
  - 目录：给出候选目录（如 `src/<模块>/`），其他值由用户通过「Other」填写；
  - 候选目录已存在但职责不符时，用 `AskUserQuestion` 询问用户（选项为「沿用并扩展职责」「新建其他目录」「取消本次执行」）。
- 工作区清单至少一条为「读写」；全部为「只读」时中断，用 `AskUserQuestion` 请用户补充读写工作区后重新确认。
- 读写工作区的目录不存在时，在项目根目录内创建该目录；本步只创建目录，禁止写入业务代码。
- 将读写工作区的新目录登记到 `docs/dev-standards/project-architecture-standards.md` 的目录树与职责表；该登记属于规范变更，按迁移信息规则写入 `docs/dev-standards/migration-info/<开发序号>-project-architecture-standards.md`。
- 按 `assets/dev-context-template.md` 写入 `docs/dev-docs/<开发序号>/dev-context.md`，内容为开发序号、分支名、项目根目录与工作区表格（名称 / 类型（只读 | 读写）/ 目录）；该文件是其他 Skill 的唯一取值来源。分支只登记名称，不锁定、不独占，由各阶段执行前按登记分支自检并切换。

进入下一步的判定条件：开发分支已创建并复核通过，A 需求文档位于 `docs/dev-docs/<开发序号>/`，工作区候选清单已整体确认、逐项确认且至少一条为「读写」、目录在项目根目录内存在，登记文件内容齐全。

### 9. 校验并收尾

- 逐项检查：两份规范文档存在且内容非空；`docs/dev-standards/migration-info/` 存在；开发信息分配模式下 `docs/dev-docs/<开发序号>/` 及其四个子目录存在、`dev-context.md` 内容齐全且工作区表格至少一条为「读写」、`<title>-requirement.md` 位于序号目录；开发分支已复核通过。
- 调用校验脚本：

```bash
# 启动检查模式
python skills/spec-manager/evals/verify_artifacts.py <项目根>

# 开发信息分配模式
python skills/spec-manager/evals/verify_artifacts.py <项目根> <开发序号>
```

脚本校验规范文档、迁移信息目录、目录骨架、登记文件与工作区表格；开发分支与各工作区目录由 Agent 按第 8 步的复核结果确认。预分配开发序号模式只需人工复核目录骨架，不调用本脚本。

全部检查通过后输出产物并结束；任一项不通过时回到对应步骤修正后重新校验，修正仍失败时中断。

## 输入 / 输出

```text
spec_manager(
  模式: "bootstrap" | "reserve" | "allocate", // 必填：bootstrap=流程启动检查；reserve=流程启动时确认开发序号并创建目录骨架；allocate=A 需求文档确认后一次性分配分支、工作区与登记文件
  项目根: string,                     // 必填：git 仓库根目录
  已确认Issue: string | null,         // allocate 可选：Q=是时为远端 Issue 链接；Q=否时为 null
  需求文档: string | null,             // allocate 必填：docs/dev-docs/<开发序号>/<title>-requirement.md；bootstrap / reserve 为 null
  开发序号: number | null,            // reserve 必填、allocate 可选：流程入口已确认的序号；reserve 未提供时才由本 Skill 扫描候选并提问确认
  分支名: string | null,              // allocate 可选：有 Issue 为 feat/<Issue编号>-<简述>，无 Issue 为 feat/<开发序号>-<简述>
  工作区: Workspace[] | null,         // allocate 可选：本次开发工作区清单（名称 / 类型 / 目录），至少一条读写；缺省按仓库扫描与 A 需求文档给出候选，经用户逐项确认
  目录架构方案: string | null,        // 可选：用户确认的目录职责描述或推荐方案；缺省按扫描结果生成
) -> SkillResult

Workspace {
  名称: string,                // 同一份登记文件内唯一，任务文件的「工作区」字段引用此名称
  类型: "只读" | "读写",       // 至少一条为「读写」
  目录: string                 // 项目根相对路径
}

SkillResult {
  status: "success" | "failed",
  artifacts: string[],        // 规范文档、迁移信息文件（如有）、docs/dev-docs/<开发序号>/ 骨架、需求文档、登记文件与分支名
  开发信息: {                 // allocate 模式返回，四项即登记文件内容；bootstrap / reserve 模式为 null
    开发序号: number,
    分支名: string,
    项目根目录: string,
    工作区: Workspace[]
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
| 执行模式无法判定 | 用户未明确本次是启动检查、预分配开发序号还是开发信息分配 | 中断；用 `AskUserQuestion` 询问（「启动检查」「预分配开发序号」「开发信息分配」）后再继续（`MODE_UNKNOWN`） |
| git 仓库不可用 | `git rev-parse --show-toplevel` 失败或返回空 | 中断并保留原始报错；提示用户检查仓库后重试（`REPO_INVALID`） |
| 缺少 A 需求文档 | 分配模式下 `<开发序号>` 目录下不存在 `<title>-requirement.md` | 中断；由用户显式调用 `$requirement-confirmer` 补齐并确认 A 需求文档后重新执行本阶段；不创建任何开发产物（`REQUIREMENT_MISSING`） |
| 开发规范缺失 | 分配模式下两份规范文档缺失 | 中断；先执行启动检查生成规范，再重新分配（`SPEC_MISSING`） |
| 目录架构方案未确认 | 项目无目录架构，且用户未选择推荐方案或自述方案 | 中断；用 `AskUserQuestion` 给出方案选项，确认后再写入（`DESIGN_UNCONFIRMED`） |
| 开发序号未确认 | 用户未确认 `<开发序号>` | 中断；用 `AskUserQuestion` 给出候选序号（含「Other」）后再创建骨架（`SEQ_UNCONFIRMED`） |
| 分支名未确认 | 用户未确认 `feat/<Issue编号>-<简述>` 或 `feat/<开发序号>-<简述>` | 中断；用 `AskUserQuestion` 确认分支名后再创建工作区（`BRANCH_UNCONFIRMED`） |
| 分支或预分配目录已存在 | 分支名已存在于 `git branch`，或预分配时 `docs/dev-docs/<开发序号>/` 已存在 | 中断；用 `AskUserQuestion` 询问（「复用已有」「换序号新建」「取消」），禁止直接覆盖（`WORKSPACE_EXISTS`） |
| 工作区未确认 | 已给出工作区候选，但用户未确认名称、类型或目录 | 中断；用 `AskUserQuestion` 逐项确认后再创建目录并登记到目录架构规范（`WORKSPACE_UNCONFIRMED`） |
| 工作区无读写项 | 工作区清单中没有任何「读写」工作区 | 中断；用 `AskUserQuestion` 请用户补充读写工作区后再写入登记文件（`WORKSPACE_NOT_WRITABLE`） |
| git 命令失败 | `git branch` 非零退出 | 中断并保留原始报错；不自动删除已创建的部分产物，提示用户确认后重试（`GIT_FAILED`） |
| 产物写入失败 | 写入 `docs/dev-standards/`、`docs/dev-docs/<开发序号>/` 或项目根内目录失败（路径非法、权限或磁盘错误） | 中断并保留原始报错；提示用户检查目录后重试（`WRITE_FAILED`） |
| 登记文件内容不全 | `dev-context.md` 缺少开发序号、分支名、项目根目录任一项，或工作区表格缺失、类型非法、没有「读写」项 | 中断；回到第 8 步补齐后重新校验（`CONTEXT_INCOMPLETE`） |
| 产物校验未通过 | 第 9 步任一项不满足，或 `verify_artifacts.py` 以退出码 1 结束 | 中断；回到对应步骤修正后重新校验（`VALIDATION_FAILED`） |

> 以上任一中断路径均须保留现场与原始报错，再向用户报告。

## 示例

### 示例 1：流程启动检查（成功）

输入：

```text
模式：bootstrap
项目根：E:\Demo-Rust
已确认Issue：null
```

关键步骤：判定为启动检查 → 扫描并生成 `docs/dev-standards/coding-standards.md` 与 `docs/dev-standards/project-architecture-standards.md`（首次生成，不写迁移信息）→ 校验通过。

输出：

```text
status: success
artifacts: [
  "docs/dev-standards/coding-standards.md",
  "docs/dev-standards/project-architecture-standards.md",
  "docs/dev-standards/migration-info/"
]
开发信息: null
errors: []
```

### 示例 2：流程启动时预分配开发序号（成功）

输入：

```text
模式：reserve
项目根：E:\Demo-Rust
开发序号：null
```

关键步骤：判定为预分配 → 扫描 `docs/dev-docs/` 取最大序号 +1 得候选 4 → 用户确认开发序号 4 → 创建 `docs/dev-docs/4/` 与 `task-list/`、`test-process/`、`task-report/`、`test-report/` → 不创建分支、不写 `dev-context.md` → 人工复核目录骨架。

输出：

```text
status: success
artifacts: [
  "docs/dev-docs/4/",
  "docs/dev-docs/4/task-list/",
  "docs/dev-docs/4/test-process/",
  "docs/dev-docs/4/task-report/",
  "docs/dev-docs/4/test-report/"
]
开发信息: null
errors: []
```

### 示例 3：A 需求文档确认后分配开发信息（成功）

输入：

```text
模式：allocate
项目根：E:\Demo-Rust
已确认Issue：https://github.com/<owner>/Demo-Rust/issues/12
需求文档：docs/dev-docs/4/order-cancel-requirement.md
开发序号：4
分支名：null
工作区：null
目录架构方案：null
```

关键步骤：沿用预分配序号 4 与已创建骨架 → 确认分支名 `feat/12-order-cancel` → 创建分支 `feat/12-order-cancel` → 复核 `docs/dev-docs/4/order-cancel-requirement.md` 已存在（不迁移）→ 按 A 需求文档提出工作区候选清单并整体确认，再逐项确认 `ordering`（读写，`src/ordering/`）与 `docs`（只读，`docs/`）→ 登记到目录架构规范并写迁移信息 → 写 `docs/dev-docs/4/dev-context.md` → 校验通过。

输出：

```text
status: success
artifacts: [
  "docs/dev-standards/coding-standards.md",
  "docs/dev-standards/project-architecture-standards.md",
  "docs/dev-standards/migration-info/4-project-architecture-standards.md",
  "docs/dev-docs/4/",
  "docs/dev-docs/4/order-cancel-requirement.md",
  "docs/dev-docs/4/dev-context.md",
  "feat/12-order-cancel"
]
开发信息: {
  开发序号: 4,
  分支名: "feat/12-order-cancel",
  项目根目录: "E:/Demo-Rust",
  工作区: [
    { 名称: "ordering", 类型: "读写", 目录: "src/ordering/" },
    { 名称: "docs", 类型: "只读", 目录: "docs/" }
  ]
}
errors: []
```

### 示例 4：分支已存在（失败）

输入：

```text
模式：allocate
项目根：E:\Demo-Rust
已确认Issue：https://github.com/<owner>/Demo-Rust/issues/12
需求文档：docs/dev-docs/4/order-cancel-requirement.md
开发序号：4
分支名：feat/12-order-cancel
```

输出：

```text
status: failed
errors: [
  { code: "WORKSPACE_EXISTS", message: "分支已存在，已暂停", recoverable: true }
]
处理动作：中断；用 `AskUserQuestion` 询问「复用已有」「换序号新建」「取消」，不得覆盖已有分支
```
