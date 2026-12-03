# B/C 状态流转流程图与开发文档：dev-doc-writer

> 对应架构状态：B 制作状态流转流程图；C 制作开发文档
> 承担 Skill：`dev-doc-writer`
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 已确认 Issue：`docs/dev-docs/12/demo-service-12-issue.md`
- 代码库上下文：`src/recent_activity/`（模拟为空目录）
- 开发上下文：开发序号 12、分支 feat/12-recent-activity

## 2. Skill 输出状态

```text
status: success
artifacts: [
  "docs/dev-docs/12/recent-activity-flowchart.md",
  "docs/dev-docs/12/recent-activity-interface-contract.md",
  "docs/dev-docs/12/recent-activity-dev-doc.md"
]
errors: []
```

## 3. 钩子状态

#### 写入流程图

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / dev-doc-writer —— 未通过\n[产物校验] dev-doc-writer —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 产物：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\recent-activity-flowchart.md\n  ✗ 缺少产物：<title>-interface-contract.md\n  ✗ 缺少产物：<title>-dev-doc.md\n\n结果：失败（2 项）"}}
```

采样说明：三份产物未齐，预期校验未通过

#### 写入接口契约

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / dev-doc-writer —— 未通过\n[产物校验] dev-doc-writer —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 产物：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\recent-activity-flowchart.md\n  ✓ 产物：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\recent-activity-interface-contract.md\n  ✗ 缺少产物：<title>-dev-doc.md\n\n结果：失败（1 项）"}}
```

采样说明：仍缺开发文档，预期校验未通过

#### 写入开发文档

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / dev-doc-writer —— 通过\n[产物校验] dev-doc-writer —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 产物：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\recent-activity-flowchart.md\n  ✓ 产物：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\recent-activity-interface-contract.md\n  ✓ 产物：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\recent-activity-dev-doc.md\n\n结果：通过"}}
```

采样说明：三份产物齐全，预期校验通过

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：后续阶段产物仍缺失，预期继续被拦截

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 状态流转流程图 | `docs/dev-docs/12/recent-activity-flowchart.md` | 已生成 |
| 接口契约 | `docs/dev-docs/12/recent-activity-interface-contract.md` | 已生成 |
| 开发文档 | `docs/dev-docs/12/recent-activity-dev-doc.md` | 已生成 |

### 产物校验脚本真实输出

#### dev-doc-writer-校验

- 命令：`python skills\dev-doc-writer\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12`
- 退出码：`0`

真实 stdout（原样）：

```text
[产物校验] dev-doc-writer —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12
  ✓ 产物：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\recent-activity-flowchart.md
  ✓ 产物：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\recent-activity-interface-contract.md
  ✓ 产物：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\recent-activity-dev-doc.md

结果：通过
```

## 5. 阶段输出与续跑命令

```text
本阶段已完成：dev-doc
- 产物：recent-activity-flowchart.md、recent-activity-interface-contract.md、recent-activity-dev-doc.md
- 校验：通过
- 下一阶段：task（task-planner）
- 人工门禁：设计终稿待人类确认

请复制下方命令，在新窗口粘贴发送：
/prompts:fitp-workflow -devId=12 -stage=task
```

## 6. 其他状态变更

- 三份产物同名使用英文 kebab-case 标题 `recent-activity`。
- 每写一份产物触发一次 PostToolUse：前两次三份未齐校验失败，第三份写完后通过。
- Stop Hook 继续拦截，且额外暴露 `migration-info` 缺失（见下方真实输出与总览的不一致记录）。
