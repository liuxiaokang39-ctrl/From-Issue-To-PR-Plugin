# 项目架构

## 1. 核心目标

本项目核心目标是通过 skills 组辅助开发者健康、快速地完成项目的开发与迭代。

- **健康**：每个阶段都有明确的输入与产物，设计与实现可追溯；出现问题时能判断错误类型，并回流到正确的阶段修复。
- **快速**：阶段职责单一、边界清晰，各 Skill 既可顺序串联走完整链路，也可按需单独调用其中一环。

## 2. 核心架构

本项目通过 skills 组间相互配合完成目标：上一个阶段的产物即下一个阶段的输入。开发链路的产物统一落在使用方项目的 `docs/` 目录下，项目文档则按其既有位置维护，形成可追溯的开发链路。核心状态流转流程图如下。

### 2.1 三类文档

架构中存在三类职责不同的文档，不可混用：

| 文档类型 | 定位 | 生命周期 | 典型位置 |
| --- | --- | --- | --- |
| **项目文档** | 描述项目**当前最新状态** | 长期维护，随代码演进持续更新 | `README.md`、`docs/` 下的常驻说明 |
| **开发规范** | 描述项目**当前最新的编码与目录约束** | 长期维护，只保留最新约束，变更写入迁移信息 | `docs/dev-standards/` |
| **开发文档** | 指导**某一次开发**的设计与实现 | 有时效性，是本次开发的一系列迁移文档 | `docs/dev-docs/` |

- 项目文档只有一个「当前版本」，始终与真实代码对齐；开发文档按序号累积，记录每次开发的迁移过程。
- 开发规范同样只有一个「当前版本」，其历史变更写入 `docs/dev-standards/migration-info/<开发序号>-<规范短名>.md`（流程启动检查引入的变更用 `000` 作为序号），规范文档内不保留历史版本。
- 迁移信息按分工存放：**规范变更**写 `docs/dev-standards/migration-info/`，与开发规范同域；**单次开发的迁移记录**（如某次开发的设计变更）写 `docs/dev-docs/<开发序号>/migration-info/`，与开发文档同域。两者互不替代。
- 因此「同步项目文档与实际代码」由 `project-doc-sync` 承担，`dev-doc-writer` 不负责项目文档；开发规范的建立与维护由 `spec-manager` 承担。

### 2.2 状态流转流程图

```mermaid
flowchart TD
    Start([开始]) --> M1[管理：流程启动时检查项目现状<br/>生成 / 更新开发规范]
    M1 --> A[需求确认<br/>写 .pending 需求文档]

    A --> Q{是否创建 Issue?}
    Q -- 是 --> A2[创建 Issue]
    Q -- 否 --> M2
    A2 --> M2[管理门禁：一次性分配开发序号、分支、工作区（只读 / 读写）<br/>迁移需求文档并写 dev-context.md 登记文件]

    subgraph DESIGN[设计阶段]
        M2 --> B[制作 / 更新状态流转流程图]
        B --> C[制作 / 更新开发文档]
        C --> D[根据流程图和文档拆分任务]
    end

    subgraph IMPL[实现与验证阶段]
        D --> E[根据任务清单编写代码]
        E --> F[根据需求与设计文档制作测试流程]
        F --> G[根据测试流程执行测试]
        G --> H{测试结果判断}
    end

    H -- 通过 --> I[同步项目文档与实际代码]
    H -- 不通过 --> J{失败原因定位}

    I --> L[CI 测试（PR 流水线）]
    L --> M{CI 测试结果判断}

    M -- 通过 --> N[提交 PR<br/>补全标题正文并转为可评审]
    N --> End([结束])
    M -- 不通过 --> J

    J -- 实现缺陷<br/>边界条件、参数校验、状态判断疏漏 --> K[直接修改代码<br/>test-runner]
    K --> G

    J -- 设计缺陷<br/>状态机定义、模块职责、数据流不合理 --> C

    J -- 测试 / 用例缺陷<br/>测试流程或断言不合理 --> F

    J -- 本地环境 / 依赖问题 --> R1[修复本地环境 / 依赖<br/>test-runner]
    R1 --> G

    J -- CI / 流水线问题<br/>构建、依赖、配置、流水线 --> R2[修复 CI 环境 / 依赖 / 流水线配置<br/>ci-runner]
    R2 --> L

    classDef management fill:#fff3cd,stroke:#b8860b,stroke-width:2px,color:#333;
    classDef decision fill:#f8d7da,stroke:#a94442,stroke-width:1.5px,color:#333;
    classDef delivery fill:#d9edf7,stroke:#31708f,stroke-width:1.5px,color:#333;

    class M1,M2 management;
    class Q,H,J,M decision;
    class I,L,N,End delivery;
```

> 顺序说明：测试通过后先同步项目文档（I），再进入 CI 测试（L / M）；CI 通过后才提交可评审 PR（N）。旧版「先提交 PR、后跑 CI」的顺序已废弃。

### 2.3 状态与 Skill 的对应关系

| 状态 | 承担 Skill | 主要输入 | 主要产物 |
| --- | --- | --- | --- |
| A 需求明确 | `requirement-confirmer` | 用户口述需求、项目背景或已有 Issue | `docs/dev-docs/.pending/<title>-requirement.md`（经用户确认的 A 需求文档）；询问「是否创建 Issue」 |
| A2 创建 Issue | `issue-writer` | A 需求文档 | 远端 Issue（链接 + 编号）；不写本地留档 |
| 管理：规范与开发信息（不占阶段序号） | `spec-manager` | 项目代码与目录现状（规范检查）；A 需求文档与可选 Issue（开发信息分配） | `docs/dev-standards/rust-coding-standards.md`、`docs/dev-standards/project-architecture-standards.md`、`docs/dev-docs/<开发序号>/` 目录骨架、迁移后的 `docs/dev-docs/<开发序号>/<title>-requirement.md`、`docs/dev-docs/<开发序号>/dev-context.md`（开发序号、分支名、项目根目录、工作区表格）与分支（有 Issue 为 `feat/<Issue编号>-<简述>`，无 Issue 为 `feat/<开发序号>-<简述>`） |
| B 制作状态流转流程图 | `dev-doc-writer` | 已确认的 A 需求文档 | `docs/dev-docs/<开发序号>/<title>-flowchart.md`（状态流转） |
| C 制作开发文档 | `dev-doc-writer` | A 需求文档、代码库上下文、状态流转流程图 | `docs/dev-docs/<开发序号>/<title>-interface-contract.md`、`<title>-dev-doc.md`（数据结构、函数定义） |
| D 拆分任务 | `task-planner` | 开发文档与流程图 | `docs/dev-docs/<开发序号>/task-list/` 下的任务文件与 `执行顺序.md` |
| E 编写代码 | `implementer` | 开发文档、流程图、任务清单 | 代码改动、`docs/dev-docs/<开发序号>/task-report/` 任务报告、关键 Rust 任务的 tracing 日志 |
| F 制作测试流程 | `test-planner` | A 需求文档、开发文档、真实实现 | `docs/dev-docs/<开发序号>/test-process/` 三份测试流程文档及所需资源（允许整层跳过并标注） |
| G / H / J / R1 / K 执行测试与修复 | `test-runner` | 三份测试流程文档、工作区代码 | 执行记录、`docs/dev-docs/<开发序号>/test-report/` 测试报告；实现缺陷（K）修复代码与复测结果；本地环境 / 依赖（R1）修复记录；测试 / 用例缺陷（F）与设计缺陷（C）的失败报告 |
| I 同步项目文档与实际代码 | `project-doc-sync` | 测试通过的 Rust 代码、rustdoc JSON 与 AST 事实、现有项目文档 | 公有接口源码 `///` 文档、`docs/data-struct-and-interface/<模块名>/` 模块接口与数据结构文档、项目说明（本版本仅支持 Rust）；不更新 `dev-context.md` |
| L / M CI 测试 | `ci-runner` | 登记分支、A 需求文档、开发文档、测试报告 | 草稿 PR、CI 检查结果；R2 只修复 CI / 依赖 / 流水线配置；不写本地 CI 报告 |
| N 提交 PR | `pr-creator` | 草稿 PR、A 需求文档、开发文档、测试报告 | 同一个 PR 的标题与正文、转为可评审；不写本地 PR 副本 |

> B 与 C 由 `dev-doc-writer` 一并产出、均需人类批准后定稿：状态流转流程图是后续任务拆分、编码、测试与 CI 修复的共同设计基线。`spec-manager` 是管理角色、不占阶段序号：流程启动时由入口命令调用一次做规范检查（生成 / 更新两份规范，变更写迁移信息）；`requirement-confirmer` 确认 A 需求文档后调用一次，一次性分配开发序号、分支与本次开发工作区，创建目录骨架、迁移 `.pending` 需求文档并写入 `dev-context.md`。开发规范、序号目录骨架、开发上下文登记文件与开发分支只由 `spec-manager` 创建与登记，其他 Skill 只读规范、只按登记值执行；分支只登记名称、不锁定，由各阶段执行前按登记值自检并切换。I 由 `project-doc-sync` 承担，只回写项目文档，不改动开发文档，也不更新 `dev-context.md`。

### 2.4 各 Skill 职责

| Skill | 职责 | 对应状态 |
| --- | --- | --- |
| `requirement-confirmer` | 帮助开发者收敛真实需求，写 A 需求文档，并询问是否创建 Issue；Q=是调用 `issue-writer`，Q=否直接调用 `spec-manager` | A |
| `issue-writer` | 读取 A 需求文档，确认 Issue 正文与远端仓库类型并创建远端 Issue；不分配开发信息、不写本地留档 | A2 |
| `spec-manager` | 管理角色：建立并维护开发规范，一次性分配开发序号、分支与工作区清单（至少一条读写），创建目录骨架、迁移 `.pending` 需求文档并写登记文件 | 管理角色（不占阶段序号） |
| `dev-doc-writer` | 根据 A 需求文档制作状态流转流程图、公有接口契约与开发文档 | B、C |
| `task-planner` | 将开发文档根据状态流转拆分成任务列表 | D |
| `implementer` | 根据任务列表编写代码，并为关键 Rust 任务补 tracing 日志 | E |
| `test-planner` | 根据 A 需求文档、状态流转、开发文档、真实代码制作测试流程 | F |
| `test-runner` | 执行测试并判断结果，处理实现缺陷（K）与本地环境 / 依赖问题（R1），对测试 / 用例缺陷（F）与设计缺陷（C）产出失败报告 | G、H、J、R1、K |
| `project-doc-sync` | 根据实际代码更新项目文档（I），不更新 `dev-context.md` | I |
| `ci-runner` | 创建或复用草稿 PR 触发 CI、监控并判断结果，只修复 CI / 依赖 / 流水线配置（R2），业务实现缺陷回流 `test-runner` | L、M |
| `pr-creator` | 复用 CI 草稿 PR，补全标题与正文并转为可评审（N），不做 CI 与代码修复 | N |

### 2.5 回流路径

流程图中的失败统一进入 J 定位原因，再按性质分流：

| 路径 | 触发条件 | 回到的状态 | 含义 |
| --- | --- | --- | --- |
| H → J → K → G | 实现缺陷（边界条件、参数校验、状态判断疏漏） | G 执行测试 | 设计成立，由 `test-runner` 直接修正实现并在 K 后回 G 复测 |
| H → J → R1 → G | 本地环境 / 依赖问题 | G 执行测试 | 由 `test-runner` 修复本地环境或依赖后回 G 复测，不改业务代码 |
| H → J → C | 设计缺陷（按已批准的状态流转图实现仍无法完成需求） | C 制作开发文档 | 设计本身不合理，须重新设计开发文档与流程图，再重新拆分与实现 |
| H → J → F | 测试 / 用例缺陷（测试流程或断言不合理） | F 制作测试流程 | 由 `test-planner` 重新校准测试流程后回到 G |
| M → J → R2 → L | CI / 流水线问题（构建、依赖、配置、流水线） | L CI 测试 | 由 `ci-runner` 只修复 CI / 依赖 / 流水线配置后重新触发 CI |
| M → J → K → G | CI 暴露的业务实现缺陷 | G 执行测试 | 由 `test-runner` 修正实现后重新执行测试，再进入 I / L / M |
| M → J → C / F | CI 暴露的设计或测试 / 用例缺陷 | C / F | 按设计缺陷或测试 / 用例缺陷回到对应阶段 |

`I 同步项目文档与实际代码` 位于「测试通过」与「CI 测试」之间：只有经测试验证的代码才回写项目文档，保证项目文档与真实实现一致。`L / M CI 测试` 由 `ci-runner` 执行，通过后才由 `pr-creator` 在 N 阶段把同一个草稿 PR 转为可评审；CI 不通过时不允许绕过 CI 直接提交 PR。开发文档（含流程图）是本次开发的迁移记录，不随代码回写，也不再作为项目现状的依据。

## 3. 「设计错误」的定义

**如果根据已批准的状态流转图设计的代码并不能完成需求，视为设计错误。**

该定义决定了流程中的判断标准：

- 判定依据是**需求能否完成**；状态流转图与代码都是达成需求的手段，不以代码是否与流程图逐条一致作为设计错误的判据。
- 按已批准的状态流转图实现却仍无法完成需求 → 设计错误，须回到 B / C 重新设计状态流转图与开发文档；不得改代码迁就测试或 CI，也不得修改流程图迁就代码。
- 设计本身成立、仅实现细节有瑕疵（边界条件、参数校验、状态判断疏漏）→ 非代码设计错误，允许直接修改代码。
