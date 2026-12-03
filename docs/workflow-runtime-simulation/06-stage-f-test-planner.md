# F 制作测试流程：test-planner

> 对应架构状态：F 根据需求与代码制作测试流程
> 承担 Skill：`test-planner`
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 需求 Issue 留档、开发文档、流程图、任务清单与任务报告
- 真实实现：按契约模拟的最近记录查询与接口

## 2. Skill 输出状态

```text
status: success
artifacts: [
  "docs/dev-docs/12/test-process/1-unit-whitebox-test-process.md",
  "docs/dev-docs/12/test-process/2-integration-whitebox-test-process.md",
  "docs/dev-docs/12/test-process/3-real-deployment-blackbox-test-process.md"
]
errors: []
```

## 3. 钩子状态

#### 写入单元测试流程

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / test-planner —— 未通过\n[产物校验] test-planner —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 测试流程文档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-process\\1-unit-whitebox-test-process.md\n  ✗ 缺少测试流程文档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-process\\2-integration-whitebox-test-process.md\n  ✗ 缺少测试流程文档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-process\\3-real-deployment-blackbox-test-process.md\n\n结果：失败（2 项）"}}
```

采样说明：三份测试流程未齐，预期校验未通过

#### 写入集成测试流程

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / test-planner —— 未通过\n[产物校验] test-planner —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 测试流程文档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-process\\1-unit-whitebox-test-process.md\n  ✓ 测试流程文档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-process\\2-integration-whitebox-test-process.md\n  ✗ 缺少测试流程文档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-process\\3-real-deployment-blackbox-test-process.md\n\n结果：失败（1 项）"}}
```

采样说明：仍缺真实部署黑盒流程，预期校验未通过

#### 写入黑盒测试流程

- 脚本：`hooks/post_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "[产物校验] 开发序号 12 / test-planner —— 通过\n[产物校验] test-planner —— C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\n  ✓ 测试流程文档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-process\\1-unit-whitebox-test-process.md\n  ✓ 测试流程文档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-process\\2-integration-whitebox-test-process.md\n  ✓ 测试流程文档：C:\\Users\\34082\\AppData\\Local\\Temp\\fitp-sim\\demo-service\\docs\\dev-docs\\12\\test-process\\3-real-deployment-blackbox-test-process.md\n\n结果：通过"}}
```

采样说明：三份流程齐全，预期校验通过

#### 阶段收尾检查

- 脚本：`hooks/stop_check.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"decision": "block", "reason": "【产物收尾提醒】开发序号 12 下仍有未落盘或缺失的产物：\n- B/C 开发文档：缺少 migration-info\n- N 提交 PR：缺少 -pr.md\n请补齐后再收尾；若本次只做部分阶段，请向用户说明并忽略与当前阶段无关的条目。"}
```

采样说明：G 与 N 产物仍缺失，预期继续被拦截

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 单元白盒流程 | `test-process/1-unit-whitebox-test-process.md` | 已生成 |
| 集成白盒流程 | `test-process/2-integration-whitebox-test-process.md` | 已生成 |
| 真实部署黑盒流程 | `test-process/3-real-deployment-blackbox-test-process.md` | 已生成 |

### 产物校验脚本真实输出

#### test-planner-校验

- 命令：`python skills\test-planner\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12`
- 退出码：`0`

真实 stdout（原样）：

```text
[产物校验] test-planner —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12
  ✓ 测试流程文档：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\test-process\1-unit-whitebox-test-process.md
  ✓ 测试流程文档：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\test-process\2-integration-whitebox-test-process.md
  ✓ 测试流程文档：C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service\docs\dev-docs\12\test-process\3-real-deployment-blackbox-test-process.md

结果：通过
```

## 5. 阶段输出与续跑命令

```text
本阶段已完成：test-plan
- 产物：test-process/ 下三份测试流程文档
- 校验：通过
- 下一阶段：test-run（test-runner）
- 人工门禁：无

请复制下方命令，在新窗口粘贴发送：
/prompts:fitp-workflow -devId=12 -stage=test-run
```

## 6. 其他状态变更

- 三份测试流程按固定文件名落盘，PostToolUse 逐份校验：前两次未通过，第三份写入后通过。
