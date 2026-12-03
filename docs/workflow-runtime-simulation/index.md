# from-issue-to-pr 主链路运行状态模拟

> 本目录按 `docs/project-architecture.md` 的状态流转，模拟插件在虚构使用方仓库 `demo-service` 上从 A 到 N 的完整主链路。
> 每个阶段一份记录，包含假输入、Skill 输出状态、钩子状态、产物状态、阶段输出与续跑命令。

## 1. 模拟设定

| 项 | 值 |
| --- | --- |
| 插件根目录 | `E:/From-Issue-To-PR-Plugin` |
| 使用方假项目 | `%TEMP%/fitp-sim/demo-service`（隔离目录，不触碰本仓库） |
| 仓库名 | `demo-service` |
| Issue | #12「登录成功后展示最近一周操作记录」（模拟，不真实创建） |
| 开发序号 | 12 |
| 分支 | `feat/12-recent-activity` |
| PR | #34（模拟，不真实创建） |
| 流程标记 | `.git/from-issue-to-pr/workflow-active` |
| 管理授权标记 | `.git/from-issue-to-pr/spec-manager.lock` |

模拟口径：

- **Skill 输出**：按各 `SKILL.md` 的输入输出契约模拟，不真实调用模型执行完整 Skill。
- **钩子**：`hooks/` 下四类脚本用假 JSON 事件在隔离目录真实执行，stdout 与退出码原样记录。
- **校验**：各 Skill 的 `evals/verify_artifacts.py` 与 `task-planner/scripts/topo_sort.py` 真实执行；`project-doc-sync` 无校验脚本。
- **仓库改动**：本仓库代码、分支、worktree、现有文档均未改动。

## 2. 状态流转总表

| 顺序 | 状态 | 入口命令 / 触发 | 承担 Skill | 输出状态 | 主要产物 | 钩子观测 | 结果 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0a | 管理：启动检查 | `/prompts:fitp-workflow` 无参数 | spec-manager | success | 两份开发规范、迁移信息目录 | SessionStart 注入；PreToolUse 规范写入先拒后放 | 校验通过 |
| 0b | 管理：开发信息分配 | A 阶段内调用 | spec-manager | success | 序号目录骨架、dev-context.md、分支名 | 持锁建目录与写登记文件被放行 | 校验通过 |
| 1 | A 需求确认 | 无参数启动后进入 | issue-writer | success | Issue #12（模拟）、`demo-service-12-issue.md` | gh 命令放行；写留档后自动校验通过；Stop 拦截 | 校验通过 |
| 2 | B/C 流程图与开发文档 | `-stage=dev-doc` | dev-doc-writer | success | flowchart / interface-contract / dev-doc | 逐份写入触发校验：失败→失败→通过；Stop 拦截 | 校验通过 |
| 3 | D 拆分任务 | `-stage=task` | task-planner | success | 2 个任务文件、execution-order.md | 校验先失败后通过；真实 topo_sort 生成顺序 | 校验通过 |
| 4 | E 编写代码 | `-stage=implement` | implementer | success | 2 份任务报告、代码改动（模拟） | 任务报告逐份校验；git commit 放行 | 校验通过 |
| 5 | F 测试流程 | `-stage=test-plan` | test-planner | success | 三份测试流程文档 | 逐份校验：失败→失败→通过 | 校验通过 |
| 6 | G/H 执行测试 | `-stage=test-run` | test-runner | success | test-report.md | 写入后校验通过 | 全部场景通过 |
| 7 | I 项目文档同步 | `-stage=doc-sync` | project-doc-sync | success | 模块接口等 4 份文档 | PostToolUse 无映射、无校验脚本 | 未自动校验 |
| 8 | L/M/N CI 与 PR | `-stage=pr` | pr-creator | success | PR #34（模拟）、`demo-service-34-pr.md` | admin 合并与强推被拒；写副本后校验通过 | 校验通过 |

## 3. 状态流转图

```mermaid
flowchart TD
    M1[管理：启动检查<br/>两份规范 + 迁移目录] -.-> A
    A[A 需求确认<br/>Issue #12 + 本地留档] --> M2[管理：开发信息分配<br/>序号 12 / 分支 / 工作区]
    M2 --> B[B 状态流转流程图]
    B --> C[C 开发文档]
    C --> D[D 拆分任务]
    D --> E[E 编写代码]
    E --> F[F 制作测试流程]
    F --> G[G 执行测试]
    G --> H{测试结果判断}
    H -- 通过 --> I[I 同步项目文档]
    H -- 不通过 --> J{错误类型判断}
    J -- 非代码设计错误 --> K[直接修改代码]
    K --> F
    J -- 代码设计错误 --> C
    I --> L[L CI 测试]
    L --> M{CI 结果判断}
    M -- 通过 --> N[N 提交 PR]
    M -- 不通过 --> J

    style A fill:#e8f2ff,stroke:#3b82f6
    style B fill:#e8f2ff,stroke:#3b82f6
    style C fill:#e8f2ff,stroke:#3b82f6
    style D fill:#e8f2ff,stroke:#3b82f6
    style E fill:#e8f2ff,stroke:#3b82f6
    style F fill:#e8f2ff,stroke:#3b82f6
    style G fill:#e8f2ff,stroke:#3b82f6
    style I fill:#e8f2ff,stroke:#3b82f6
    style L fill:#e8f2ff,stroke:#3b82f6
    style N fill:#e8f2ff,stroke:#3b82f6
```

蓝色节点为本次模拟实际走通的路径；`H -- 不通过` 与 `M -- 不通过` 的回流分支本期未进入。

## 4. 钩子生效条件与观测结果

| Hook | 触发条件 | 本次观测 |
| --- | --- | --- |
| SessionStart | 流程标记有效 | 注入 8 阶段与入口说明；标记删除后无输出 |
| PreToolUse | 流程标记有效，工具为 Bash/Write/Edit/MultiEdit/apply_patch | 规范与序号目录越权写入被拒；强推与 admin 合并被拒；普通 git/gh 命令放行 |
| PostToolUse | 流程标记有效，且写入 `docs/dev-docs/<序号>/` 下可识别产物 | 写产物后自动运行对应 Skill 校验，结果以 `additionalContext` 回传 |
| Stop | 流程标记有效 | 各阶段收尾均因后续产物缺失而 `block`；全部产物齐全后放行 |

关键观测：PreToolUse 与 Stop 的「拦截」都表现为脚本退出码 0，真正的判定在 stdout 的 `permissionDecision` / `decision` 字段，调用方不能只看退出码。

## 5. 已发现的口径不一致（已修复）

下列 5 项已在分支 `feat/15-doc-consistency-and-doc-sync-verify` 按 `skills/` 与 `hooks/` 的现有实现修复（对应 Issue #15）。

| # | 原问题 | 修复结果 |
| --- | --- | --- |
| 1 | **开发规范目录**：`project-architecture.md` 写 `docs/development-standards/`，而 `skills/` 与 `hooks/` 实际读写 `docs/dev-standards/` | 架构文档统一改为 `docs/dev-standards/` |
| 2 | **架构规范文件名**：架构文档写 `project-directory-architecture-spec.md`，`spec-manager` 实际使用 `project-architecture-standards.md` | 架构文档统一改为 `project-architecture-standards.md` |
| 3 | **迁移信息位置**：架构文档把规范变更与单次开发迁移混写为 `docs/development-standards/migration-info/<序号>-<规范名>.md`，Stop Hook 却要求 `docs/dev-docs/<序号>/migration-info/` 存在 | 架构文档按分工描述：规范变更写 `docs/dev-standards/migration-info/`，单次开发迁移写 `docs/dev-docs/<开发序号>/migration-info/`；`dev-doc-writer` 与 Stop Hook 行为不变 |
| 4 | **开发上下文文件名**：架构文档写 `开发上下文.md`，`skills/` 与 `hooks/` 实际统一使用 `dev-context.md` | 架构文档 2.2 流程图节点、2.3 表格与注释统一改为 `dev-context.md` |
| 5 | **project-doc-sync 无自动校验**：没有 `evals/verify_artifacts.py`，PostToolUse 产物映射未覆盖 `docs/data-struct-and-interface/` | 新增 `skills/project-doc-sync/evals/verify_artifacts.py`（校验 4 类文档存在、非空、路径与命名正确）；PostToolUse 新增该路径映射，按流程标记下唯一 `dev-context.md` 推断开发序号，多序号时回退产物格式校验，结果以 `additionalContext` 回传 |

## 6. 文件索引

| 文件 | 内容 |
| --- | --- |
| [00-spec-manager-bootstrap.md](00-spec-manager-bootstrap.md) | 启动检查、规范生成、SessionStart 注入 |
| [01-spec-manager-allocate.md](01-spec-manager-allocate.md) | 开发序号、分支、工作区分配与登记 |
| [02-stage-a-issue-writer.md](02-stage-a-issue-writer.md) | A 阶段：需求确认与 Issue 留档 |
| [03-stage-bc-dev-doc-writer.md](03-stage-bc-dev-doc-writer.md) | B/C 阶段：流程图、接口契约、开发文档 |
| [04-stage-d-task-planner.md](04-stage-d-task-planner.md) | D 阶段：任务拆分与执行顺序 |
| [05-stage-e-implementer.md](05-stage-e-implementer.md) | E 阶段：编码与任务报告 |
| [06-stage-f-test-planner.md](06-stage-f-test-planner.md) | F 阶段：三份测试流程 |
| [07-stage-ghjk-test-runner.md](07-stage-ghjk-test-runner.md) | G/H 阶段：测试执行与通过判定 |
| [08-stage-i-project-doc-sync.md](08-stage-i-project-doc-sync.md) | I 阶段：项目文档同步 |
| [09-stage-lmn-pr-creator.md](09-stage-lmn-pr-creator.md) | L/M/N 阶段：CI 与 PR，以及流程收尾 |
| [10-hook-negative-scenarios.md](10-hook-negative-scenarios.md) | 拦截与门禁负向场景汇总 |

## 7. 复现说明

1. 在系统临时目录建立假项目，写入 `docs/dev-standards/`、`docs/dev-docs/12/` 骨架与 `.git/from-issue-to-pr/workflow-active`。
2. 以假 JSON 事件调用 `hooks/session_start.py`、`pre_tool_use.py`、`post_tool_use.py`、`stop_check.py`，将 `cwd` 指向假项目。
3. 逐阶段写入模拟产物，并在每次写入后调用 PostToolUse；产物齐全后调用各 Skill 的 `evals/verify_artifacts.py`。
4. 全部过程只发生在临时目录；本仓库 `git status` 保持干净。
