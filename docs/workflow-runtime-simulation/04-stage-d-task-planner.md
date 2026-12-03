# D 拆分任务：task-planner

> 对应架构状态：D 根据流程图和文档拆分任务
> 承担 Skill：`task-planner`
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 开发文档：`recent-activity-dev-doc.md`
- 流程图：`recent-activity-flowchart.md`
- 开发上下文工作区：recent-activity（读写）、docs（只读）

## 2. Skill 输出状态

```text
status: success
artifacts: [
  "docs/dev-docs/12/task-list/001-add-activity-query.md",
  "docs/dev-docs/12/task-list/002-expose-activity-api.md",
  "docs/dev-docs/12/task-list/execution-order.md"
]
errors: []
```

## 3. 钩子状态

#### 写入任务001

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / task-planner —— 未通过\n[产物校验] task-planner —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 任务目录：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\task-list\n  ✓ 开发上下文登记文件：2 个工作区\n  ✓ 任务文件 001-add-activity-query.md：JSON 头与工作区引用合法\n  ✗ 缺少执行顺序文件：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\task-list\\execution-order.md\n\n结果：失败（1 项）"}}
```

采样说明：任务未齐且无执行顺序，预期校验未通过

#### 写入任务002

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / task-planner —— 未通过\n[产物校验] task-planner —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 任务目录：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\task-list\n  ✓ 开发上下文登记文件：2 个工作区\n  ✓ 任务文件 001-add-activity-query.md：JSON 头与工作区引用合法\n  ✓ 任务文件 002-expose-activity-api.md：JSON 头与工作区引用合法\n  ✗ 缺少执行顺序文件：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\task-list\\execution-order.md\n\n结果：失败（1 项）"}}
```

采样说明：缺少 execution-order.md，预期校验未通过

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：E 之后与 PR 产物仍缺失，预期继续被拦截

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 任务 001 | `docs/dev-docs/12/task-list/001-add-activity-query.md` | 已生成，JSON 头合法 |
| 任务 002 | `docs/dev-docs/12/task-list/002-expose-activity-api.md` | 已生成，依赖 001 |
| 执行顺序 | `docs/dev-docs/12/task-list/execution-order.md` | 由真实 topo_sort.py 生成 |

### 产物校验脚本真实输出

#### topo_sort 生成执行顺序

- 命令：`python skills/task-planner/scripts/topo_sort.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\task-list -o C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\task-list\execution-order.md`
- 退出码：`0`

真实 stdout（原样）：

```text
已写入 C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\task-list\execution-order.md
```

#### task-planner-校验

- 命令：`python skills\task-planner\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12`
- 退出码：`0`

真实 stdout（原样）：

```text
[产物校验] task-planner —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12
  ✓ 任务目录：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\task-list
  ✓ 开发上下文登记文件：2 个工作区
  ✓ 任务文件 001-add-activity-query.md：JSON 头与工作区引用合法
  ✓ 任务文件 002-expose-activity-api.md：JSON 头与工作区引用合法
  ✓ 执行顺序文件 execution-order.md：覆盖全部任务且顺序满足依赖

结果：通过
```

## 5. 阶段输出与续跑命令

```text
本阶段已完成：task
- 产物：task-list/001-add-activity-query.md、002-expose-activity-api.md、execution-order.md
- 校验：通过
- 下一阶段：implement（implementer）
- 人工门禁：无

请复制下方命令，在新窗口粘贴发送：
/prompts:fitp-workflow -devId=12 -stage=implement
```

## 6. 其他状态变更

- 执行顺序由 `skills/task-planner/scripts/topo_sort.py` 真实生成，非人工排序。
- 任务文件工作区引用已登记名称 `recent-activity` 与类型「读写」，校验脚本核对通过。
