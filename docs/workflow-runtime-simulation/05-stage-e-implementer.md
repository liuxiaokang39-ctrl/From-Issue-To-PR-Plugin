# E 编写代码：implementer

> 对应架构状态：E 根据任务清单编写代码
> 承担 Skill：`implementer`
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 开发文档与流程图
- 任务清单：001-add-activity-query、002-expose-activity-api
- 执行顺序：001 → 002

## 2. Skill 输出状态

```text
status: success
artifacts: [
  "docs/dev-docs/12/task-report/001-add-activity-query.md",
  "docs/dev-docs/12/task-report/002-expose-activity-api.md"
]
errors: []
代码改动: 模拟（本期不引入真实仓库代码改动）
```

## 3. 钩子状态

#### 写入任务报告001

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / implementer —— 未通过\n[产物校验] implementer —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 任务报告：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\task-report\\001-add-activity-query.md\n  ✗ 缺少任务报告：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\task-report\\002-expose-activity-api.md\n\n结果：失败（1 项）"}}
```

采样说明：任务报告未齐，预期校验未通过

#### 写入任务报告002

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / implementer —— 通过\n[产物校验] implementer —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 任务报告：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\task-report\\001-add-activity-query.md\n  ✓ 任务报告：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\task-report\\002-expose-activity-api.md\n\n结果：通过"}}
```

采样说明：任务报告齐全，预期校验通过

#### git-commit-放行

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout：`（空）`

采样说明：普通提交命令放行

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：F/G/N 产物仍缺失，预期继续被拦截

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 任务报告 001 | `docs/dev-docs/12/task-report/001-add-activity-query.md` | 已生成 |
| 任务报告 002 | `docs/dev-docs/12/task-report/002-expose-activity-api.md` | 已生成 |

### 产物校验脚本真实输出

#### implementer-校验

- 命令：`python skills\implementer\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12`
- 退出码：`0`

真实 stdout（原样）：

```text
[产物校验] implementer —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12
  ✓ 任务报告：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\task-report\001-add-activity-query.md
  ✓ 任务报告：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\task-report\002-expose-activity-api.md

结果：通过
```

## 5. 阶段输出与续跑命令

```text
本阶段已完成：implement
- 产物：task-report/001-add-activity-query.md、002-expose-activity-api.md
- 校验：通过
- 下一阶段：test-plan（test-planner）
- 人工门禁：无

请复制下方命令，在新窗口粘贴发送：
/prompts:fitp-workflow -devId=12 -stage=test-plan
```

## 6. 其他状态变更

- 任务报告与任务文件一一对应，命名一致。
- 源码改动按契约模拟，未写入任何真实源码；`git commit` 等普通命令被 Hook 放行。
