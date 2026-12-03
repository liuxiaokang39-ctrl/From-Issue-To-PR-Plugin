# A 需求确认并创建 Issue：issue-writer

> 对应架构状态：A 需求明确
> 承担 Skill：`issue-writer`
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 用户口述需求：登录成功后展示最近一周的操作记录
- 范围边界：不涉及操作明细导出
- 需求列表：1）登录后展示最近一周操作记录（必要）；2）记录关键操作日志（必要）

## 2. Skill 输出状态

```text
status: success
artifacts: [
  "https://github.com/owner/demo-service/issues/12（模拟，未真实创建）",
  "docs/dev-docs/12/demo-service-12-issue.md"
]
开发信息: 见《01-spec-manager-allocate.md》
errors: []
```

## 3. 钩子状态

#### gh-issue-create-放行

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout：`（空）`

采样说明：非危险命令放行

#### 越权写新序号目录-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "开发序号目录只能由 spec-manager 创建。该操作被 from-issue-to-pr 插件拦截；需要该操作时请调用 spec-manager，或在用户确认后由用户本人手工执行。"}}
```

采样说明：非 spec-manager 不得新建开发序号目录

#### 越权mkdir新序号目录-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "开发序号目录只能由 spec-manager 创建。该操作被 from-issue-to-pr 插件拦截；需要该操作时请调用 spec-manager，或在用户确认后由用户本人手工执行。"}}
```

采样说明：非 spec-manager 不得新建开发序号目录

#### 写入Issue留档

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / issue-writer —— 通过\n[产物校验] issue-writer —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ Issue 本地留档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\demo-service-12-issue.md\n\n结果：通过"}}
```

采样说明：PostToolUse 自动运行 issue-writer 校验

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info、-dev-doc.md/-flowchart.md/-interface-contract.md\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：此时仅完成 A 阶段，预期被收尾门禁拦截

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 远端 Issue | `https://github.com/owner/demo-service/issues/12` | 模拟数据，未调用 gh |
| Issue 留档 | `docs/dev-docs/12/demo-service-12-issue.md` | 已生成 |

### 产物校验脚本真实输出

#### issue-writer-校验

- 命令：`python skills\issue-writer\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12`
- 退出码：`0`

真实 stdout（原样）：

```text
[产物校验] issue-writer —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12
  ✓ Issue 本地留档：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\demo-service-12-issue.md

结果：通过
```

## 5. 阶段输出与续跑命令

```text
本阶段已完成：A 需求确认
- 产物：docs/dev-docs/12/demo-service-12-issue.md
- 校验：通过
- 下一阶段：dev-doc（dev-doc-writer）
- 人工门禁：无

请复制下方命令，在新窗口粘贴发送：
/prompts:fitp-workflow -devId=12 -stage=dev-doc
```

## 6. 其他状态变更

- 远端 Issue 与 PR 均为模拟数据，未真实调用 `gh`，符合本期范围约束。
- 本地留档按 `<仓库名>-<issue编号>-issue.md` 命名。
- A 阶段结束时 Stop Hook 被触发：因后续阶段产物缺失而返回 `block`（见下方真实输出）。
