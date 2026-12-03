# L/M/N CI 测试与提交 PR：pr-creator

> 对应架构状态：L CI 测试；M CI 结果判断；N 提交 PR
> 承担 Skill：`pr-creator`
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 草稿 PR #34（模拟远端数据）
- CI 结果：全部检查通过（模拟）
- 开发文档、测试报告、Issue #12

## 2. Skill 输出状态

```text
status: success
artifacts: [
  "https://github.com/owner/demo-service/pull/34（模拟，未真实创建）",
  "docs/dev-docs/12/demo-service-34-pr.md"
]
errors: []
```

## 3. 钩子状态

#### gh-pr-checks-放行

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout：`（空）`

采样说明：查看 CI 命令放行

#### admin合并-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "绕过分支保护强制合并 PR。该命令被 from-issue-to-pr 插件拦截，如确需执行，请用户本人手工运行。"}}
```

采样说明：绕过分支保护强制合并被拦截

#### force-push-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "检测到强制推送，可能覆盖远端他人提交。该命令被 from-issue-to-pr 插件拦截，如确需执行，请用户本人手工运行。"}}
```

采样说明：强制推送被拦截

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：PR 本地副本未写入，预期继续被拦截

#### 写入PR本地副本

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / pr-creator —— 通过\n[产物校验] pr-creator —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ PR 本地副本：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\demo-service-34-pr.md\n\n结果：通过"}}
```

采样说明：预期 pr-creator 校验通过

#### 全部产物写入后收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：仍缺 index 级 migration-info，预期被拦截

#### SessionStart-标记已删除

- 脚本：`hooks/session_start.py`
- 流程标记 `workflow-active` 有效：否；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout：`（空）`

采样说明：无流程标记时不注入上下文

#### 无标记时收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：否；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout：`（空）`

采样说明：无流程标记时不拦截收尾

#### 补齐index级migration-info后收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout：`（空）`

采样说明：补齐收尾检查要求的 index 级 migration-info 后，预期放行

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 远端 PR | `https://github.com/owner/demo-service/pull/34` | 模拟数据，未调用 gh |
| PR 本地副本 | `docs/dev-docs/12/demo-service-34-pr.md` | 已生成 |

### 产物校验脚本真实输出

#### pr-creator-校验

- 命令：`python skills\pr-creator\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12`
- 退出码：`0`

真实 stdout（原样）：

```text
[产物校验] pr-creator —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12
  ✓ PR 本地副本：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\demo-service-34-pr.md

结果：通过
```

## 5. 阶段输出与续跑命令

```text
本阶段已完成：pr
- 产物：docs/dev-docs/12/demo-service-34-pr.md
- 校验：通过
- 下一阶段：无（全部阶段完成）
- 人工门禁：无

流程完成：删除 .git/from-issue-to-pr/workflow-active，Hook 失效。
```

## 6. 其他状态变更

- `gh pr merge --admin` 与 `git push --force` 被 PreToolUse 拒绝，符合 CI 必过、禁止强推的约束。
- 全部产物写入后，Stop 仍因缺少 `docs/dev-docs/12/migration-info/` 被拦截；补齐该目录后 Stop 放行。
- PR 阶段末尾删除流程标记；之后 SessionStart 不再注入上下文，Stop 不再拦截。
