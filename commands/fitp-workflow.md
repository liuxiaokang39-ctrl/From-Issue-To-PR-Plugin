---
description: 全流程唯一入口：显式启动流程并激活 Hook 门禁 → 启动检查 → 确认开发序号并创建序号目录 → 需求询问 → 逐阶段直接调度对应 Skill；支持用 Issue 链接复用已建 Issue，并可用 -devId 配合 -stage / -reStage 从阶段断点续跑
argument-hint: "[Issue链接] | -devId=<开发序号> -stage=<阶段名> | -devId=<开发序号> -reStage=<回流阶段名>"
---

本命令直接按阶段调度对应 Skill，不经过任何编排 Agent；各阶段的具体做法以对应 Skill 的 `SKILL.md` 为准。本命令是本插件唯一的全流程入口，也是唯一允许激活 Hook 的入口，不保留旧命令别名；各阶段的独立入口见 `commands/fitp-<阶段短名>.md`。

## 流程启动门禁

每次调用本命令（含全流程启动、复用 Issue 启动与阶段续跑三种入口）都必须先激活 Hook，再进入后续步骤：

1. 在项目根目录创建或重写标记文件 `.git/from-issue-to-pr/workflow-active`；父目录不存在时一并创建，写入当前时间戳即可（重写该文件即刷新有效期）。
2. 标记是 Hook 的唯一放行依据，自最近一次刷新起 24 小时内有效，每次调用本命令都会自动刷新。
3. 标记创建失败时中断并报告，不进入任何阶段。
4. 未通过本命令启动的对话（包括单独调用阶段 Skill 或阶段独立命令）不激活 Hook：插件不注入工作流上下文、不拦截收尾、不干预工具调用。
5. `pr` 阶段完成时删除该标记文件，结束 Hook 生效；未删除时最迟 24 小时后自动失效。

可用终端执行下列命令创建或刷新标记（也可用等价的文件写入方式）：

```powershell
python -c "import pathlib,time; p=pathlib.Path('.git/from-issue-to-pr/workflow-active'); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(str(int(time.time())), encoding='utf-8')"
```

## 入口判定

按 `$ARGUMENTS` 判定，只允许以下三种形态：

| 形态 | 参数 | 行为 |
| --- | --- | --- |
| 全流程启动 | 空 | 激活 Hook → 启动检查 → 确认开发序号并创建序号目录 → 需求询问 → A 阶段（`requirement-confirmer`） |
| 复用 Issue 启动 | 仅一个 Issue 链接 | 激活 Hook → 启动检查 → 确认开发序号并创建序号目录 → 跳过需求询问 → A 阶段复用该 Issue |
| 阶段续跑 | `-devId=<开发序号>`，且只带 `-stage=<阶段名>` 或 `-reStage=<回流阶段名>` 之一 | 激活 Hook → 校验参数 → 直接从指定阶段继续 |

三种形态以外的参数一律拒绝执行并提示正确用法，不猜测用户意图。拒绝情形包括：同时出现 `-stage` 与 `-reStage`、缺少 `-devId`、阶段名不在允许范围、`-devId` 不是正整数、参数中混入多余内容。

## 入口一：全流程启动（无参数）

1. 先按「流程启动门禁」激活 Hook。
2. 调用 `spec-manager`（bootstrap）做启动检查；启动检查失败时中断，不进入后续步骤。
3. 扫描 `docs/dev-docs/` 取现有最大序号 +1 作为候选，用 `AskUserQuestion` 请用户确认开发序号（其他值由用户通过「Other」填写）；确认后调用 `spec-manager`（reserve）创建 `docs/dev-docs/<开发序号>/` 目录骨架（先建目录，暂不写 `dev-context.md`、不创建分支）。
4. 用纯文本输出「请描述本次开发计划的需求」，不要改用选项式提问。
5. 用户描述需求后，以该需求为基础进入 A 阶段，调用 `requirement-confirmer`：确认范围边界、逐条需求与验收标准，把 A 需求文档直接写入 `docs/dev-docs/<开发序号>/<title>-requirement.md`，询问「是否创建 Issue」；选「创建 Issue」时由 `requirement-confirmer` 调用 `issue-writer`，随后由 `requirement-confirmer` 统一调用 `spec-manager`（allocate）创建分支、确认工作区并写完整 `dev-context.md`。

## 入口二：复用已建 Issue（参数为 Issue 链接）

1. 先按「流程启动门禁」激活 Hook。
2. 调用 `spec-manager`（bootstrap）做启动检查；失败时中断。
3. 按入口一第 3 步确认开发序号并调用 `spec-manager`（reserve）创建序号目录骨架。
4. 跳过需求询问，不重复创建 Issue；把该 Issue 链接交给 A 阶段，调用 `requirement-confirmer`，由其读取 Issue 内容整理为 A 需求文档并经用户复核确认，直接写入 `docs/dev-docs/<开发序号>/<title>-requirement.md`。
5. `requirement-confirmer` 写入需求文档后跳过「是否创建 Issue」询问，直接调用 `spec-manager`（allocate）创建分支、确认工作区并写 `dev-context.md`；不重复创建 Issue，也不写 Issue 本地留档。

## 入口三：阶段续跑（-devId / -stage / -reStage）

### 参数约束

- 先按「流程启动门禁」激活 Hook，再校验参数。
- `-devId` 必填且为正整数；`docs/dev-docs/<devId>/` 与 `docs/dev-docs/<devId>/dev-context.md` 必须存在，且登记内容（开发序号、分支名、项目根目录、工作区表格）齐全、工作区至少一条「读写」。任一项缺失或不存在时中断，禁止自行创建目录、补编号或猜测登记值。
- `-stage` 与 `-reStage` 互斥，必须且只能出现一个。
- `-stage` 允许取值：`dev-doc` / `task` / `implement` / `review` / `test-plan` / `test-run` / `ci` / `pr`；A 阶段只通过无参数启动或携带 Issue 链接进入，`project-doc-sync` 不在主链路中，只能通过独立命令 `/prompts:fitp-doc-sync` 执行。
- `-reStage` 允许取值：`implement` / `dev-doc` / `test-plan` / `test-run`。
- 使用 `-reStage` 时只按回流目标进入对应阶段，不强制要求失败报告或 CI 失败项存在；各阶段产物的存在性由对应 Skill 的 `evals/` 校验，不在命令层拦截。
- 续跑入口不重跑启动检查、不再询问需求、不复用旧对话中的临时结论；开发序号、分支、项目根目录与工作区只取自开发上下文登记文件，其余输入只取自 `docs/dev-docs/<devId>/` 下的产物与远端 PR。

### 阶段与 Skill 映射

按阶段名直接调用对应 Skill，不经过编排 Agent：

| 阶段名 | Skill | 阶段结束后正常续跑 |
| --- | --- | --- |
| `requirement`（A 阶段，由启动入口进入） | `requirement-confirmer`（Q=是时内部调用 `issue-writer`） | `-stage=dev-doc` |
| `dev-doc` | `dev-doc-writer` | `-stage=task` |
| `task` | `task-planner` | `-stage=implement` |
| `implement` | `implementer` | `-stage=review` |
| `review` | `conformance-reviewer` | 通过：`-stage=test-plan`；不通过：按用户选择输出 `-reStage=implement` / `-reStage=dev-doc`，选择「暂不处理」时不输出命令 |
| `test-plan` | `test-planner` | `-stage=test-run` |
| `test-run` | `test-runner` | 通过：`-stage=ci`（K 修复改动了业务实现代码时先经 `conformance-reviewer` 审查）；失败：按回流目标使用 `-reStage` |
| `ci` | `ci-runner` | 通过：`-stage=pr`；失败：按回流目标使用 `-reStage` |
| `pr` | `pr-creator` | 无（全部完成，只汇报并删除 Hook 标记） |

`project-doc-sync` 已移出主链路，不再出现在上述映射与状态流转中；需要同步项目文档时，由用户单独执行 `/prompts:fitp-doc-sync`。

每次调用只推进一个阶段（A 阶段通过启动入口执行，其余阶段通过 `-stage` 续跑）；该阶段完成或失败即停止，不自动跨阶段继续。

## 阶段结束输出

每个阶段结束后按固定模板汇报，并给出可直接复制的下一阶段命令；`pr` 阶段与独立步骤 `project-doc-sync` 完成后只汇报、不输出命令，`pr` 阶段同时删除 `.git/from-issue-to-pr/workflow-active` 标记。正常完成与需回流的输出分别使用下列模板，首行固定，命令前的提示语固定。

正常推进：

```text
本阶段已完成：<阶段名>
- 产物：<产物路径>
- 校验：<通过 / 未通过>
- 下一阶段：<下一阶段名>（<Skill>）
- 人工门禁：<无 / 待用户确认的事项>

如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段
/prompts:fitp-workflow -devId=<实际开发序号> -stage=<下一阶段>
```

失败回流：

```text
本阶段未完成，需回流：<阶段名>
- 相关产物（可选）：<失败报告路径 / CI 失败项>
- 回流目标：<implement / dev-doc / test-plan / test-run>
- 回流原因：<实现偏离设计（审查不通过）/ 设计错误 / 测试用例缺陷 / 实现缺陷>

如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段
/prompts:fitp-workflow -devId=<实际开发序号> -reStage=<回流目标>
```

`review` 阶段审查不通过时使用「失败回流」模板：首行写「本阶段未完成，需回流：代码符合性审查」，回流目标为用户选择的 `implement` 或 `dev-doc`，回流原因写「实现偏离设计（审查不通过）」；用户选择「暂不处理」时只汇报结论、不输出回流命令。审查通过的下一阶段固定为 `test-plan`，使用「正常推进」模板。

回流目标判定：按发现阶段区分。测试执行（`test-runner`）阶段：实现缺陷（K）与本地环境 / 依赖问题（R1）由 `test-runner` 就地修复并复测，不输出回流命令；测试 / 用例缺陷（F）回到 `test-plan`（`-reStage=test-plan`），设计缺陷（C）回到 `dev-doc`（`-reStage=dev-doc`）。CI（`ci-runner`）阶段：业务实现缺陷（K）回到 `test-run`（`-reStage=test-run`）；测试 / 用例缺陷（F）回到 `test-plan`；设计缺陷（C）回到 `dev-doc`；CI / 依赖 / 流水线配置问题（R2）由 `ci-runner` 就地修复并重新等待 CI，不输出回流命令。`conformance-reviewer` 审查不通过属于回流：选择 implementer 修复回到 `implement`（`-reStage=implement`），选择修改设计回到 `dev-doc`（`-reStage=dev-doc`），选择暂不处理时不输出命令。判定依据不足时用 `AskUserQuestion` 向用户确认，不自行猜测。

### 非阶段回流与命令产出

`spec-manager`、`requirement-confirmer`、`task-planner` 不作为 `-reStage` 目标；对应失败按下列方式人工恢复后，重新执行原阶段命令：

| 回流目标 | 触发场景 | 操作方式 |
| --- | --- | --- |
| `spec-manager` | 开发上下文登记缺失或不一致 | 由用户显式调用 `$spec-manager` 补齐或修正登记信息，再重新执行原阶段命令 |
| `requirement-confirmer` | A 需求文档缺失或未确认 | 由用户显式调用 `$requirement-confirmer` 补齐并确认 A 需求文档；再重新执行原阶段命令 |
| `task-planner` | 任务清单或执行顺序缺失 | 使用 `-stage=task` 重新进入任务拆分补齐，再重跑原阶段命令 |

回流命令由结束阶段的 Skill 输出：`test-runner` 输出其 F / C（含其触发的 E2 不通过）对应命令；`ci-runner` 输出其 K / F / C（含其触发的 E2 不通过）对应命令；`conformance-reviewer` 仅在独立调用或由 `implementer` 触发时输出命令，被 `test-runner` / `ci-runner` 触发时只回传结论与建议去向，由调用方输出。

## 执行约束

- 每次调用必须先激活 Hook 标记，再进入阶段执行；标记创建失败时中断，禁止在未激活状态下继续。
- 未通过本命令启动的对话中禁止依赖 Hook 的上下文注入、收尾拦截与工具拦截；单独调用阶段 Skill 或阶段独立命令时不激活 Hook。
- 启动检查只在全流程启动与复用 Issue 启动两个入口执行；阶段续跑入口禁止重跑启动检查。
- 开发序号在流程启动时由 `spec-manager`（reserve）确认并创建目录骨架，需求确认后由 `spec-manager`（allocate）完成分支、工作区与登记文件；流程推进禁止自行编号、创建或删除分支；分支状态由各阶段执行前自检，不符时切换到登记分支，切换失败中断。
- A 需求文档直接写入 `docs/dev-docs/<开发序号>/<title>-requirement.md`，不设暂存目录，也不迁移需求文档。
- 禁止跳过阶段、并行推进两个阶段，或在阶段产物校验未通过时输出续跑命令。
- 人工门禁（设计终稿确认、真实部署黑盒测试审核、PR 语言确认等）未通过时中止当前阶段，不输出越过门禁的续跑命令。
- 阶段结束输出必须使用上述固定模板：正常块首行为「本阶段已完成」，回流块首行为「本阶段未完成，需回流」，命令前固定输出「如有其他补充，可在对话框继续说明；如无其他补充，则复制此命令并在对话框输入以执行下一阶段」；正常块只给 `-stage`，回流块只给 `-reStage`。
