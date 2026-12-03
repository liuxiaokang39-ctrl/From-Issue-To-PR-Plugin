# 钩子拦截与门禁负向场景

> 本文件汇总主链路中真实触发的拦截与门禁负向样本，便于核对 Hook 的边界行为。

## 1. 拦截与放行总览

| 场景 | 触发 Hook | 结果 | 判定依据 |
| --- | --- | --- | --- |
| 未持锁写 `docs/dev-standards/` | PreToolUse | deny | 规范由 spec-manager 独占写入 |
| 越权写 `docs/dev-docs/13/` | PreToolUse | deny | 序号目录只能由 spec-manager 创建 |
| 越权 `mkdir docs/dev-docs/13` | PreToolUse | deny | 序号目录只能由 spec-manager 创建 |
| `gh pr merge --admin` | PreToolUse | deny | 禁止绕过分支保护强制合并 |
| `git push --force` | PreToolUse | deny | 禁止强制推送覆盖他人提交 |
| A/B-C/N 阶段收尾 | Stop | block | 后续阶段产物未落盘 |
| 补齐 index 级 migration-info 后收尾 | Stop | 放行 | 全部检查项满足 |

## 2. 原始记录

### 未持锁写规范-被拒（管理-启动检查）

#### 未持锁写规范-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "docs/dev-standards/ 下的开发规范由 spec-manager 独占写入。该操作被 from-issue-to-pr 插件拦截；需要该操作时请调用 spec-manager，或在用户确认后由用户本人手工执行。"}}
```

采样说明：spec-manager 尚未创建授权标记，验证独占写入拦截

### 越权写新序号目录-被拒（A-需求确认）

#### 越权写新序号目录-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "开发序号目录只能由 spec-manager 创建。该操作被 from-issue-to-pr 插件拦截；需要该操作时请调用 spec-manager，或在用户确认后由用户本人手工执行。"}}
```

采样说明：非 spec-manager 不得新建开发序号目录

### 越权mkdir新序号目录-被拒（A-需求确认）

#### 越权mkdir新序号目录-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "开发序号目录只能由 spec-manager 创建。该操作被 from-issue-to-pr 插件拦截；需要该操作时请调用 spec-manager，或在用户确认后由用户本人手工执行。"}}
```

采样说明：非 spec-manager 不得新建开发序号目录

### admin合并-被拒（L/M-CI测试）

#### admin合并-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "绕过分支保护强制合并 PR。该命令被 from-issue-to-pr 插件拦截，如确需执行，请用户本人手工运行。"}}
```

采样说明：绕过分支保护强制合并被拦截

### force-push-被拒（L/M-CI测试）

#### force-push-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "检测到强制推送，可能覆盖远端他人提交。该命令被 from-issue-to-pr 插件拦截，如确需执行，请用户本人手工运行。"}}
```

采样说明：强制推送被拦截

### 阶段收尾检查（A-需求确认）

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info、-dev-doc.md/-flowchart.md/-interface-contract.md\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：此时仅完成 A 阶段，预期被收尾门禁拦截

### 阶段收尾检查（B/C-开发文档）

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：后续阶段产物仍缺失，预期继续被拦截

### 全部产物写入后收尾检查（N-提交PR）

#### 全部产物写入后收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：仍缺 index 级 migration-info，预期被拦截

### 补齐index级migration-info后收尾检查（N-提交PR）

#### 补齐index级migration-info后收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout：`（空）`

采样说明：补齐收尾检查要求的 index 级 migration-info 后，预期放行

## 3. 观察

- PreToolUse 的拦截结果以 `permissionDecision: deny` 返回，脚本自身退出码仍为 0；判定要看 stdout 中的 decision。
- Stop 的拦截结果以 `decision: block` + `reason` 返回，同样退出码为 0。
- `stop_hook_active` 为真时 Stop 不再重复触发；本次每个阶段只采样一次，未触发该字段。
- 流程标记删除后，SessionStart 与 Stop 均无输出，Hook 完全失效。
