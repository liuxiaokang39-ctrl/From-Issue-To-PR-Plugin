---
name: requirement-confirmer
description: 需求确认阶段（阶段 A）：通过对话把模糊需求收敛为一份经用户确认的 A 需求文档，先确认「做什么 / 不做什么」再逐条确认需求与验收标准，直接写入 docs/dev-docs/<开发序号>/<title>-requirement.md；随后询问「是否创建 Issue」——是则调用 issue-writer 创建远端 Issue，否则直接调用 spec-manager 完成开发信息分配。仅在用户显式调用本 Skill（如 `$requirement-confirmer`）或由 `/prompts:fitp-workflow` 调度时使用，不得因对话中出现相关关键词自动触发。
compatibility: python3.12+；创建 Issue 时依赖 git 与 gh CLI（GitHub CLI），执行时需已登录认证。
metadata:
  author: XK_XK
  version: 2.0
---

# requirement-confirmer

把用户口述的模糊需求，收敛为一份经用户确认的 A 需求文档，并在「是否创建 Issue」分叉后衔接 `issue-writer` 与 `spec-manager`，是整条开发链路的起点。

## 适用场景

- 适用：仅在用户显式调用本 Skill（如 `$requirement-confirmer`）或由 `/prompts:fitp-workflow` 调度时使用；适用于用户给出模糊、零散或未成型需求，需要先确认范围边界、逐条需求与验收标准，再决定是否创建 Issue 的场景；也适用于携带已建 Issue 链接启动时，把 Issue 内容整理为 A 需求文档并复用。
- 不适用：需求已完全明确且已存在 A 需求文档（直接进入 `dev-doc-writer`）；Issue 正文确认与创建（由 `issue-writer` 处理）；开发序号、分支与工作区分配（由 `spec-manager` 处理）。

## 必要前提

1. **需求描述可用**：用户已给出原始需求，或已提供可读取的 Issue 链接；两者都没有时，用 `AskUserQuestion` 询问需求来源（「口述需求」「已有 Issue」），不得自行假设。
2. **需求可收敛**：能通过对话确认范围边界、逐条需求与验收标准；存在未决项时必须继续提问，不得进入写文档步骤。
3. **开发序号与目录骨架已就绪**：开发序号已由流程启动时经用户确认，且 `docs/dev-docs/<开发序号>/` 目录骨架已由 `spec-manager`（reserve）创建；独立调用本 Skill 时，从 `docs/dev-docs/*/dev-context.md` 定位开发序号（唯一候选直接使用，多个候选时用 `AskUserQuestion` 确认，无候选时中断并提示改用 `/prompts:fitp-workflow` 启动）。不满足时中断并报告（`CONTEXT_MISSING`）。
4. **标题可确定**：能从需求标题归纳出英文 kebab-case 短名 `<title>`（全小写、不含中文）；无法确定时用 `AskUserQuestion` 给出候选并请用户确认（`PARAM_UNKNOWN`）。
5. **下游可调用**：`issue-writer`（Q=是时）与 `spec-manager`（开发信息分配）可用；不可用时中断并报告，不自行替代。

## 执行约束

- 必须：只保留用户确认过的需求，不添加未经确认的需求、字段或章节（奥卡姆剃刀）。
- 必须：先确认「本期做什么、不做什么」，再确认具体需求；顺序不得颠倒。
- 必须：凡「是否需要该需求」「需求本身」「期望行为」「期望结果」存在不明确处，一律向用户提问并由用户决定；禁止自行脑补、假设或替用户拍板。
- 必须：A 需求文档固定写入 `docs/dev-docs/<开发序号>/<title>-requirement.md`；开发序号取自流程启动时的预分配结果或 `dev-context.md` 登记值，不得自行编号，`<title>` 为英文 kebab-case 短名。
- 必须：「是否创建 Issue」必须在 A 需求文档确认后、调用下游前，用 `AskUserQuestion` 询问，选项为「创建 Issue」「不创建 Issue」；Q=是调用 `issue-writer`，Q=否直接调用 `spec-manager`。
- 必须：开发规范（`docs/dev-standards/`）、开发上下文登记文件（`docs/dev-docs/<开发序号>/dev-context.md`）只读，禁止写入或改写；目录骨架由 `spec-manager` 创建，本 Skill 只写 `<title>-requirement.md`。
- 必须：凡需要向用户提问或确认的环节（范围边界、需求与验收标准、标题、需求文档正文、是否创建 Issue、失败处理去向），一律使用 `AskUserQuestion`（或同类选项式接口）给出可选方案，禁止只以纯文本开放式提问；用户可通过「Other」补充选项之外的内容。唯一例外为流程启动时由入口输出的「请描述本次开发计划的需求」。
- 禁止：把已被推翻、已过时的旧需求写入 A 需求文档——文档只包含最新需求。
- 禁止：本 Skill 自行创建 Issue、分配开发序号、创建分支、创建 `<开发序号>` 目录或写 `dev-context.md`；这些动作分别由 `issue-writer` 与 `spec-manager` 完成（A 需求文档写入已创建的序号目录除外）。
- 只能修改：`docs/dev-docs/<开发序号>/<title>-requirement.md`；不新增其他文件或目录。

**参考文件**：本 Skill 附带两份参考材料，此处仅**显式声明其存在**，不展开其正文：

- `assets/requirement-template.md`（A 需求文档结构模板）：**仅在撰写 A 需求文档时**读取并据其结构撰写；
- `evals/verify_artifacts.py`（校验 A 需求文档的位置、命名与内容非空）：**仅在第 6 步校验时**调用。

## 工作流程

### 1. 判定入口并读取已有信息

- **全新需求**：输入为用户口述的原始需求，继续第 2 步。
- **复用已有 Issue**：用 `gh issue view <Issue编号> --json title,body` 读取远端 Issue 标题与正文，作为已确认需求的来源；仍需按第 2、3 步与用户复核范围边界、逐条需求与验收标准，不得直接跳过确认。确认后写入 A 需求文档并直接进入第 6 步（Issue 已存在，无需询问 Q）。
- 复用入口下若 Issue 无法读取（认证失败、编号错误或网络错误），中断并保留原始报错，提示用户检查 Issue 或改用口述需求（`INPUT_INVALID`）。

入口与需求来源确定后，进入第 2 步。

### 2. 先确认「做什么 / 不做什么」，再确认背景与目标

使用 `AskUserQuestion` 先确认范围边界，再补齐背景与目标；每个问题都给出可选方案：

- **本期做什么**（范围边界）；
- **本期不做什么**（范围边界）；
- **为什么做**；
- **解决什么问题**；
- **提供什么功能**。

范围边界确认后，才能进入第 3 步；不得颠倒顺序。

### 3. 逐条确认需求与验收标准

对每一条需求，使用 `AskUserQuestion` 逐项确认：「必要需求 / 可选需求」必须作为二选一选项给出，其余问题给出可选方案，开放式内容由用户通过「Other」补充：

- **这条需求是必要需求还是可选需求**；
- **使用场景是什么**（什么条件下触发）；
- **系统应如何表现**（行为）；
- **如何验证达成**（可观察、可验证的结果）。

### 4. 汇总并确认 A 需求文档

按 `assets/requirement-template.md` 汇总为 A 需求文档，只写最新确认的需求，不允许有未确认内容。

**参考文件**：本 Skill 附带 `assets/requirement-template.md`（A 需求文档结构模板）。此处仅**显式声明其存在**；**仅在本步骤撰写 A 需求文档时**读取该模板，其余阶段不展开其正文。

先归纳英文 kebab-case 短名 `<title>`，用 `AskUserQuestion` 请用户确认；再用 `AskUserQuestion` 请用户确认需求文档正文，选项为「确认并继续」「需要修改」「暂不继续」。用户确认后写入 `docs/dev-docs/<开发序号>/<title>-requirement.md`。

文档写入成功后，进入第 5 步（复用已有 Issue 时直接进入第 6 步）。

### 5. 询问「是否创建 Issue」并分叉

用 `AskUserQuestion` 询问「是否创建 Issue」，选项为「创建 Issue」「不创建 Issue」：

- **创建 Issue**：调用 `issue-writer`，传入开发序号与 A 需求文档路径，取得 Issue 链接与编号；`issue-writer` 失败时中断，保留已写入的 A 需求文档并报告错误，不进入第 6 步。
- **不创建 Issue**：记录本次开发无 Issue，直接进入第 6 步。

### 6. 调用 spec-manager 分配开发信息

用 A 需求文档路径与第 5 步得到的 Issue 链接（无则传 `null`）调用一次 `spec-manager`（模式为「开发信息分配」），沿用流程启动时已预分配的开发序号，取得开发序号、分支名、项目根目录与工作区清单四项返回值。

- `spec-manager` 负责复核目录骨架、写开发上下文登记文件并创建分支；A 需求文档已由本 Skill 直接写入序号目录，`spec-manager` 不再迁移需求文档；本 Skill 只接收返回值，不重复确认或改写。
- 调用失败或返回信息不完整时中断，保留已写入的 A 需求文档并报告缺失项，禁止自行分配序号或自建工作区（`ALLOCATE_FAILED`）。

### 7. 校验并结束

逐项检查以下内容：

- `docs/dev-docs/<开发序号>/<title>-requirement.md` 存在且内容非空；
- 已取得 `spec-manager` 返回的四项开发信息，未自行分配序号或创建工作区；
- 选择「创建 Issue」时已取得 Issue 链接与编号，选择「不创建 Issue」时确认无 Issue；
- A 需求文档只包含用户确认过的最新需求，无未确认内容或已过时需求。

**校验脚本**：本 Skill 附带 `evals/verify_artifacts.py`（校验 A 需求文档的位置、命名与内容非空）。此处仅**显式声明其存在**；**仅在本步骤**调用该脚本：

```bash
python evals/verify_artifacts.py docs/dev-docs/<开发序号>
```

全部检查通过后输出产物并结束本阶段；任一项不通过时回到对应步骤修正后重新校验。

## 输入 / 输出

```text
requirement_confirmer(
  开发序号: string,                            // 必填：流程启动时已确认、由 spec-manager 创建骨架的序号；独立调用时从 dev-context 定位
  模糊需求: string,                            // 必填：用户口述的原始需求；复用 Issue 时可为空
  已有Issue: string | null,                    // 可选：Issue 链接；非空时跳过 Q 与 Issue 创建
  需求列表: Requirement[] | null,              // 可选：与用户逐条确认后的需求（含是否必需）
  期望行为与期望结果: Map<编号, {行为, 结果}> | null, // 可选：每项需求的行为与可验证结果
  范围边界: string | null,                     // 可选：确认「做什么 / 不做什么」后写入
) -> SkillResult

SkillResult {
  status: "success" | "failed",
  artifacts: string[],        // A 需求文档路径 + 远端 Issue 地址（如有）
  issue: {                     // Q=是或复用 Issue 时返回；Q=否为 null
    编号: number,
    链接: string
  } | null,
  开发信息: {                  // 来自 spec-manager 的一次调用返回值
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
| 需求信息不足 | 存在未确认的范围边界、需求、期望行为或期望结果 | 中断；用 `AskUserQuestion` 逐条向用户提问补齐，补齐前不得写入 A 需求文档（`INPUT_INCOMPLETE`） |
| 需求来源缺失 | 既无口述需求，也无可用 Issue 链接 | 中断；用 `AskUserQuestion` 询问需求来源后再继续（`INPUT_INVALID`） |
| 标题无法确定 | 无法从需求标题归纳出英文 kebab-case 短名 | 中断；用 `AskUserQuestion` 给出候选短名请用户确认（`PARAM_UNKNOWN`） |
| 需求文档写入失败 | 写入 `docs/dev-docs/<开发序号>/<title>-requirement.md` 失败（路径非法、权限或磁盘错误） | 中断并保留原始报错；提示用户检查目录后重试（`WRITE_FAILED`） |
| 开发序号或目录骨架缺失 | 未取得已确认的开发序号，或 `docs/dev-docs/<开发序号>/` 不存在 | 中断；提示用户改用 `/prompts:fitp-workflow` 启动并预分配序号（`CONTEXT_MISSING`） |
| issue-writer 调用失败 | Issue 未创建成功，或未返回 Issue 链接与编号 | 中断；保留 A 需求文档，向用户报告 issue-writer 的错误码与原始报错（`ISSUE_CREATE_FAILED`） |
| spec-manager 调用失败 | `spec-manager` 未返回完整的四项开发信息，或执行失败 | 中断并保留已写入的 A 需求文档；向用户报告缺失项，待 `spec-manager` 补齐后再继续（`ALLOCATE_FAILED`） |
| 产物校验未通过 | 「7. 校验」中任一项不满足，或 `verify_artifacts.py` 以退出码 1 结束 | 中断；回到对应步骤修正后重新校验（`VALIDATION_FAILED`） |

## 示例

### 示例 1：口述需求、创建 Issue 并分配开发信息（成功）

输入：

```text
模糊需求：登录成功后展示最近一周的操作记录
已有Issue：null
需求列表：1. 登录后展示操作记录（必需）；2. 记录用户操作日志（必需）
期望行为与期望结果：1. 登录成功后在首页展示最近一周操作，判定=列表含当日与最近7天数据；
                     2. 记录关键操作日志，判定=日志文件有对应记录
范围边界：不涉及操作明细导出
```

关键步骤：流程启动时已预分配开发序号 12 → 确认范围与背景 → 逐条确认需求 → 确认短名 `recent-operations` 并写 `docs/dev-docs/12/recent-operations-requirement.md` → 询问 Q 选「创建 Issue」→ `issue-writer` 创建 Issue #12 → 调用 `spec-manager` 创建分支 `feat/12-recent-operations`、确认工作区并写登记文件 → 校验通过。

输出：

```text
status: success
artifacts: [
  "docs/dev-docs/12/recent-operations-requirement.md",
  "https://github.com/<owner>/From-Issue-To-PR-Skill/issues/12"
]
issue: { 编号: 12, 链接: "https://github.com/<owner>/From-Issue-To-PR-Skill/issues/12" }
开发信息: {
  开发序号: 12,
  分支名: "feat/12-recent-operations",
  项目根目录: "E:/From-Issue-To-PR-Skill",
  工作区: [
    { 名称: "ordering", 类型: "读写", 目录: "src/ordering/" },
    { 名称: "docs", 类型: "只读", 目录: "docs/" }
  ]
}
errors: []
```

### 示例 2：不创建 Issue（成功）

输入：

```text
模糊需求：给导出按钮增加 CSV 格式
已有Issue：null
需求列表：1. 导出 CSV（必需）
期望行为与期望结果：1. 点击导出生成 CSV，判定=文件可被表格工具打开且列名正确
范围边界：不涉及 Excel 格式
```

关键步骤：流程启动时已预分配开发序号 13 → 确认需求 → 写 `docs/dev-docs/13/csv-export-requirement.md` → 询问 Q 选「不创建 Issue」→ 直接调用 `spec-manager`，返回分支 `feat/13-csv-export` 与工作区 → 校验通过。

输出：

```text
status: success
artifacts: ["docs/dev-docs/13/csv-export-requirement.md"]
issue: null
开发信息: {
  开发序号: 13,
  分支名: "feat/13-csv-export",
  项目根目录: "E:/Demo",
  工作区: [{ 名称: "export", 类型: "读写", 目录: "src/export/" }]
}
errors: []
```

### 示例 3：需求信息不足（失败）

输入：

```text
模糊需求：给系统加个导出功能
已有Issue：null
需求列表：1. 导出报表（是否必需？）
期望行为与期望结果：（未确认）
```

输出：

```text
status: failed
errors: [
  { code: "INPUT_INCOMPLETE", message: "期望行为与期望结果未确认，已暂停", recoverable: true }
]
处理动作：中断；用 `AskUserQuestion` 逐条确认导出场景、期望结果与是否必需后再继续
```
