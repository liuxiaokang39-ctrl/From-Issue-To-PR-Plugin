# 管理动作 2：spec-manager 开发信息分配（allocate）

> 对应架构状态：管理角色（在 A 阶段内调用一次）
> 承担 Skill：`spec-manager`（开发信息分配模式）
> 模拟设定：仓库 `demo-service`、Issue #12、开发序号 12、分支 `feat/12-recent-activity`

> 说明：Skill 的返回值为按 `SKILL.md` 契约的模拟结果；钩子脚本与产物校验脚本为真实执行，输出原样保留。

## 1. 阶段假输入

- 已确认的 Issue：#12「登录成功后展示最近一周操作记录」（模拟远端 Issue）
- 项目根：`%TEMP%/fitp-sim/demo-service`
- 工作区候选：`src/recent_activity/`（读写）、`docs/`（只读）

## 2. Skill 输出状态

```text
status: success
开发信息: {
  开发序号: 12,
  分支名: "feat/12-recent-activity",
  项目根目录: "C:/Users/34082/AppData/Local/Temp/fitp-sim/demo-service",
  工作区: [
    { 名称: "recent-activity", 类型: "读写", 目录: "src/recent_activity/" },
    { 名称: "docs", 类型: "只读", 目录: "docs/" }
  ]
}
artifacts: [
  "docs/dev-docs/12/",
  "docs/dev-docs/12/task-list/",
  "docs/dev-docs/12/test-process/",
  "docs/dev-docs/12/task-report/",
  "docs/dev-docs/12/test-report/",
  "docs/dev-docs/12/dev-context.md"
]
errors: []
```

## 3. 钩子状态

#### 持锁建序号目录-放行

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：是
- 退出码：`0`

真实 stdout：`（空）`

采样说明：序号目录只能由 spec-manager 创建，持锁放行

#### 持锁写开发上下文-放行

- 脚本：`hooks/pre_tool_use.py`
- 流程标记 `workflow-active` 有效：是；spec-manager 授权标记 `spec-manager.lock`：是
- 退出码：`0`

真实 stdout：`（空）`

采样说明：开发上下文登记文件由 spec-manager 独占写入，持锁放行

## 4. 产物状态

| 产物 | 路径 | 状态 |
| --- | --- | --- |
| 序号目录 | `docs/dev-docs/12/` | 已创建 |
| 四个子目录 | `task-list/、test-process/、task-report/、test-report/` | 已创建 |
| 开发上下文 | `docs/dev-docs/12/dev-context.md` | 已登记，含两项工作区 |

### 产物校验脚本真实输出

#### allocate-完成

- 命令：`python skills\spec-manager\evals\verify_artifacts.py C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service 12`
- 退出码：`0`

真实 stdout（原样）：

```text
[产物校验] spec-manager —— C:\Users\34082\AppData\Local\Temp\fitp-sim\demo-service / 模式 开发信息分配 / 开发序号 12
  ✓ 规范文档：docs\dev-standards\rust-coding-standards.md
  ✓ 规范文档：docs\dev-standards\project-architecture-standards.md
  ✓ 迁移信息目录：docs\dev-standards\migration-info
  ✓ 开发序号目录：docs\dev-docs\12
  ✓ 目录骨架：docs\dev-docs\12\task-list
  ✓ 目录骨架：docs\dev-docs\12\test-process
  ✓ 目录骨架：docs\dev-docs\12\task-report
  ✓ 目录骨架：docs\dev-docs\12\test-report
  ✓ 登记值：开发序号 = 12
  ✓ 登记值：分支名 = feat/12-recent-activity
  ✓ 登记值：项目根目录 = C:/Users/34082/AppData/Local/Temp/fitp-sim/demo-service
  ✓ 工作区：recent-activity（读写）→ src/recent_activity/
  ✓ 工作区：docs（只读）→ docs/

结果：通过
```

## 5. 阶段输出与续跑命令

```text
开发信息分配成功：
- 开发序号：12
- 分支名：feat/12-recent-activity
- 项目根目录：%TEMP%/fitp-sim/demo-service
- 工作区：recent-activity（读写，src/recent_activity/）、docs（只读，docs/）
```

## 6. 其他状态变更

- 创建 `docs/dev-docs/12/` 及四个骨架子目录。
- 写入 `dev-context.md`：开发序号、分支名、项目根目录与工作区表格。
- 登记分支名 `feat/12-recent-activity`（只登记名称，不锁定）。
- 所有管理写入均在 `spec-manager.lock` 存在期间完成。
