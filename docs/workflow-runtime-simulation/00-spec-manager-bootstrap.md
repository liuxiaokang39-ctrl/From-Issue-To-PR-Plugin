# 管理动作 1：spec-manager 启动检查（bootstrap）

> 对应架构状态：管理角色（不占阶段序号）
> 承担 Skill：`spec-manager`（bootstrap 模式）
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 项目根：`%TEMP%/fitp-sim/demo-service`（隔离的假项目）
- 项目现状：`docs/` 为空，尚无开发规范、无迁移信息目录
- 流程标记：`.git/from-issue-to-pr/workflow-active` 已由入口命令创建

## 2. Skill 输出状态

```text
status: success
artifacts: [
  "docs/dev-standards/rust-coding-standards.md",
  "docs/dev-standards/project-architecture-standards.md",
  "docs/dev-standards/migration-info/"
]
errors: []
```

## 3. 钩子状态

#### 未持锁写规范-被拒

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "docs/dev-standards/ 下的开发规范由 spec-manager 独占写入。该操作被 from-issue-to-pr 插件拦截；需要该操作时请调用 spec-manager，或在用户确认后由用户本人手工执行。"}}
```

采样说明：spec-manager 尚未创建授权标记，验证独占写入拦截

#### 持锁写规范-放行

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：是
- 退出码：`0`

真实 stdout：`（空）`

采样说明：spec-manager 持锁期间允许写规范

#### 持锁建分支-放行

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：是
- 退出码：`0`

真实 stdout：`（空）`

采样说明：创建分支只允许 spec-manager 执行，持锁时放行

#### SessionStart-已激活

- 脚本：`hooks/session_start.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：否
- 退出码：`0`

真实 stdout（原样）：

```json
{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "【from-issue-to-pr 插件】业务链路含 8 个阶段 Skill：\nA 需求确认（issue-writer）→ B 状态流转流程图 / C 开发文档（dev-doc-writer）→ D 任务拆分（task-planner）→ E 编码实现（implementer）→ F 测试流程与资源（test-planner）→ G/H/J/K 执行测试（test-runner）→ I 项目文档同步（project-doc-sync）→ L/M/N 提交 PR（pr-creator）\nspec-manager 是管理角色、不占阶段序号：流程启动时调用一次检查并维护开发规范；issue-writer 创建 Issue 后调用一次，一次性分配开发序号、分支与开发项目目录工作区。\n开发规范与 docs/dev-docs/<开发序号>/dev-context.md 只由 spec-manager 写入；其他 Skill 只读规范、只按登记值执行，禁止自行分配序号或创建分支。\n产物统一落在 docs/dev-docs/<开发序号>/，项目文档按既有位置就地更新。\n固定入口命令共 2 条：/prompts:fitp-workflow（全流程 / 阶段续跑）与 /prompts:fitp-issueWriter（仅需求确认并创建 Issue）。\n无参数启动：先做启动检查，再输出「请描述本次开发计划的需求」，随后进入 A 阶段；携带 Issue 链接启动：跳过需求询问，直接复用该 Issue。\n阶段续跑：/prompts:fitp-workflow -devId=<n> -stage=<下一阶段>；测试失败回流用 -reStage=<dev-doc|implement|test-plan>；续跑不重跑启动检查、不再询问需求。\n单阶段也可直接调用对应 Skill（如 $issue-writer）；阶段结束按提示复制续跑命令到新对话继续。"}}
```

采样说明：流程标记有效时注入工作流上下文

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 规范文档 | `docs/dev-standards/rust-coding-standards.md` | 已生成 |
| 架构规范 | `docs/dev-standards/project-architecture-standards.md` | 已生成 |
| 迁移信息目录 | `docs/dev-standards/migration-info/` | 已创建 |

### 产物校验脚本真实输出

#### bootstrap-前置

- 命令：`python skills\spec-manager\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service`
- 退出码：`1`

真实 stdout（原样）：

```text
[产物校验] spec-manager —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service / 模式 启动检查 / 开发序号 未分配
  ✗ 缺少规范文档：docs\dev-standards\rust-coding-standards.md
  ✗ 缺少规范文档：docs\dev-standards\project-architecture-standards.md
  ✗ 缺少迁移信息目录：docs\dev-standards\migration-info

结果：失败（3 项）
```

#### bootstrap-完成

- 命令：`python skills\spec-manager\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service`
- 退出码：`0`

真实 stdout（原样）：

```text
[产物校验] spec-manager —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service / 模式 启动检查 / 开发序号 未分配
  ✓ 规范文档：docs\dev-standards\rust-coding-standards.md
  ✓ 规范文档：docs\dev-standards\project-architecture-standards.md
  ✓ 迁移信息目录：docs\dev-standards\migration-info

结果：通过
```

## 5. 阶段输出与续跑命令

```text
启动检查通过。
- 产物：docs/dev-standards/rust-coding-standards.md、project-architecture-standards.md、migration-info/
- 校验：通过
- 下一阶段：A 需求确认（issue-writer）
- 人工门禁：无；入口随后输出「请描述本次开发计划的需求」
```

## 6. 其他状态变更

- 创建并刷新 `workflow-active`，Hook 自此刻起生效（24 小时有效期）。
- spec-manager 写入期间创建 `spec-manager.lock`，写完删除；未持锁写入规范被 Hook 拒绝。
- 生成两份开发规范与迁移信息目录；演示用 `git branch feat/12-recent-activity` 在持锁时被放行。
