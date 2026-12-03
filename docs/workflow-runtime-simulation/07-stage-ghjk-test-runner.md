# G/H/J/K 执行测试与结果判定：test-runner

> 对应架构状态：G 根据流程测试；H 测试结果判断（通过）
> 承担 Skill：`test-runner`
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 三份测试流程文档
- 工作区代码（按契约模拟）
- 登记分支：feat/12-recent-activity

## 2. Skill 输出状态

```text
status: success
artifacts: [
  "docs/dev-docs/12/test-report/test-report.md"
]
errors: []
测试结果: 全部场景通过 → H 走「通过」分支，不进入 J/K 回流
```

## 3. 钩子状态

#### 写入测试报告

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / test-runner —— 通过\n[产物校验] test-runner —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 测试报告：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-report\\test-report.md\n\n结果：通过"}}
```

采样说明：预期 test-runner 校验通过

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：仅剩 N 产物与 migration-info，预期继续被拦截

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 测试报告 | `docs/dev-docs/12/test-report/test-report.md` | 已生成，记录三类场景与结论 |

### 产物校验脚本真实输出

#### test-runner-校验

- 命令：`python skills\test-runner\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12`
- 退出码：`0`

真实 stdout（原样）：

```text
[产物校验] test-runner —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12
  ✓ 测试报告：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\test-report\test-report.md

结果：通过
```

## 5. 阶段输出与续跑命令

```text
本阶段已完成：test-run
- 产物：test-report/test-report.md
- 校验：通过
- 下一阶段：doc-sync（project-doc-sync）
- 人工门禁：无

请复制下方命令，在新窗口粘贴发送：
/prompts:fitp-workflow -devId=12 -stage=doc-sync
```

## 6. 其他状态变更

- 本次主链路模拟走 H「通过」分支，未进入 J 错误类型判断，也未产生失败报告。
- 回流路径 H→J→K→F、H→J→C、M→J 不在本期范围内。
